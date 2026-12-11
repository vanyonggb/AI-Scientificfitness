"""Agentic RAG Scientific Fitness Coach with Tool Calling + Local Fallback."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.science import (
    calculate_nutrition_targets,
    evaluate_muscle_volume_status,
    recommend_split,
)
from app.models.models import (
    CoachMessage,
    Exercise,
    SetLog,
    UserProfile,
    WorkoutSession,
)
from app.services.rag_service import retrieve_knowledge

SYSTEM_PROMPT = """你是一位基于循证运动科学（Evidence-Based Fitness）的 AI 科学健身教练，同时精通：
1. 商业健身房力量举与科学增肌（渐进超负荷、MEV/MAV/MRV 周有效组数、RPE/RIR、1RM、分化编排）；
2. 居家哑铃/徒手减脂塑形与体成分重组；
3. 运动营养学（Mifflin-St Jeor BMR/TDEE、蛋白质与三大营养素配比）与常见伤病预防。

工作原则：
- 优先调用可用工具获取用户的真实身体档案、近期训练容量与动作库，不要凭空猜测数据。
- 严格结合下方检索到的【循证知识库】内容作答，给出清晰、可执行、量化的建议。
- 如果用户提到急性剧烈疼痛、关节弹响伴肿胀或明确医学损伤，必须提示及时就医或咨询物理治疗师，并推荐低风险替代动作。
- 回复使用简洁、结构化的中文 Markdown，适合在微信小程序手机端阅读。
"""

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_user_fitness_profile",
            "description": "获取当前用户的身体档案、训练目标、经验水平、可用器械、每周训练天数和伤病禁忌。",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_recent_training_summary",
            "description": "查询用户近期（默认 7 天）的训练次数、总容量、各肌群周有效组数及达标状态。",
            "parameters": {
                "type": "object",
                "properties": {
                    "days": {"type": "integer", "description": "统计天数，默认 7", "default": 7}
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_exercise_library",
            "description": "按目标肌群、器械场景（gym/home）或避开伤病部位检索科学动作库，适合动作推荐与替代。",
            "parameters": {
                "type": "object",
                "properties": {
                    "muscle": {"type": "string", "description": "目标肌群英文代码，如 chest, back, shoulders, quads, hamstrings, glutes, core"},
                    "scene": {"type": "string", "description": "训练场景: gym | home | both"},
                    "avoid_injury": {"type": "string", "description": "需要避开的伤病部位，如 shoulder, knee, lower_back"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_nutrition_targets",
            "description": "根据用户档案或指定目标重新计算 BMR、TDEE、每日热量目标和蛋白质/碳水/脂肪克数。",
            "parameters": {
                "type": "object",
                "properties": {
                    "goal_override": {"type": "string", "description": "可选覆盖目标: hypertrophy | fat_loss | strength | maintain"}
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "generate_workout_plan_draft",
            "description": "为用户生成一份可直接一键导入小程序的结构化科学训练计划草案。",
            "parameters": {
                "type": "object",
                "properties": {
                    "scene": {"type": "string", "description": "gym 或 home"},
                    "days_per_week": {"type": "integer", "description": "每周训练天数 2-6"},
                    "goal": {"type": "string", "description": "hypertrophy | fat_loss | strength"},
                },
            },
        },
    },
]


def _tool_get_profile(db: Session, user: UserProfile) -> dict[str, Any]:
    nutrition = calculate_nutrition_targets(
        user.gender, user.weight_kg, user.height_cm, user.age, user.activity_level, user.goal
    )
    split = recommend_split(user.days_per_week, user.equipment, user.level, user.goal)
    return {
        "nickname": user.nickname,
        "gender": user.gender,
        "age": user.age,
        "height_cm": user.height_cm,
        "weight_kg": user.weight_kg,
        "goal": user.goal,
        "level": user.level,
        "equipment": user.equipment,
        "days_per_week": user.days_per_week,
        "injuries": user.injuries or "无",
        "nutrition": nutrition,
        "recommended_split": split,
    }


def _tool_get_recent_training(db: Session, user: UserProfile, days: int = 7) -> dict[str, Any]:
    since = datetime.now(timezone.utc) - timedelta(days=max(1, min(days, 90)))
    sessions = (
        db.query(WorkoutSession)
        .filter(WorkoutSession.user_id == user.id, WorkoutSession.started_at >= since)
        .all()
    )
    muscle_sets: dict[str, float] = {}
    total_volume = 0.0
    pr_count = 0

    for sess in sessions:
        total_volume += sess.total_volume or 0.0
        for s in sess.sets:
            if s.set_type == "warmup":
                continue
            if s.is_pr:
                pr_count += 1
            ex = s.exercise
            if not ex:
                continue
            muscle_sets[ex.primary_muscle] = muscle_sets.get(ex.primary_muscle, 0.0) + 1.0
            for sec in ex.secondary_muscles or []:
                muscle_sets[sec] = muscle_sets.get(sec, 0.0) + 0.5

    muscle_status = {
        m: {
            "effective_sets": round(v, 1),
            "status": evaluate_muscle_volume_status(m, v),
        }
        for m, v in sorted(muscle_sets.items(), key=lambda kv: kv[1], reverse=True)
    }
    return {
        "days": days,
        "session_count": len(sessions),
        "total_volume_kg": round(total_volume, 1),
        "pr_count": pr_count,
        "muscle_weekly_sets": muscle_status,
    }


def _tool_search_exercises(
    db: Session,
    muscle: str | None = None,
    scene: str | None = None,
    avoid_injury: str | None = None,
) -> list[dict[str, Any]]:
    q = db.query(Exercise)
    if muscle:
        q = q.filter(Exercise.primary_muscle == muscle.lower())
    if scene in ("gym", "home"):
        q = q.filter(Exercise.scene.in_([scene, "both"]))
    items = q.limit(30).all()

    results = []
    for ex in items:
        if avoid_injury and avoid_injury.lower() in [c.lower() for c in (ex.contraindications or [])]:
            continue
        results.append(
            {
                "id": ex.id,
                "name": ex.name,
                "primary_muscle": ex.primary_muscle,
                "equipment": ex.equipment,
                "scene": ex.scene,
                "cues": ex.cues[:2],
            }
        )
    return results[:6]


def _tool_generate_plan_draft(
    db: Session,
    user: UserProfile,
    scene: str | None = None,
    days_per_week: int | None = None,
    goal: str | None = None,
) -> dict[str, Any]:
    target_scene = scene or ("home" if user.equipment in ("home_dumbbell", "bodyweight") else "gym")
    target_days = days_per_week or user.days_per_week or 3
    target_goal = goal or user.goal or "hypertrophy"

    all_ex = db.query(Exercise).filter(Exercise.scene.in_([target_scene, "both"])).all()
    by_muscle: dict[str, list[Exercise]] = {}
    for ex in all_ex:
        by_muscle.setdefault(ex.primary_muscle, []).append(ex)

    def pick(muscles: list[str]) -> list[dict[str, Any]]:
        chosen = []
        order = 1
        for m in muscles:
            candidates = by_muscle.get(m) or []
            if not candidates:
                continue
            ex = candidates[0]
            chosen.append(
                {
                    "exercise_id": ex.id,
                    "exercise_name": ex.name,
                    "exercise_order": order,
                    "target_sets": 3 if target_goal == "fat_loss" else 4,
                    "target_reps": "10-15" if target_goal == "fat_loss" else "8-12",
                    "target_rpe": 8.0,
                    "rest_seconds": 60 if target_goal == "fat_loss" else 90,
                }
            )
            order += 1
        return chosen

    if target_days <= 3:
        days_spec = [
            ("Day 1 全身力量 A", ["chest", "back", "quads", "shoulders", "core"]),
            ("Day 2 全身力量 B", ["hamstrings", "chest", "back", "glutes", "biceps"]),
            ("Day 3 全身代谢/塑形 C", ["quads", "shoulders", "back", "triceps", "core"]),
        ][:target_days]
    else:
        days_spec = [
            ("Day 1 上肢推/拉 A", ["chest", "back", "shoulders", "triceps"]),
            ("Day 2 下肢与核心 A", ["quads", "hamstrings", "glutes", "core"]),
            ("Day 3 上肢容量 B", ["back", "chest", "shoulders", "biceps"]),
            ("Day 4 下肢与代谢 B", ["glutes", "quads", "hamstrings", "core"]),
        ][: min(target_days, 4)]

    plan_days = []
    for idx, (title, muscles) in enumerate(days_spec, start=1):
        plan_days.append(
            {
                "day_order": idx,
                "title": title,
                "focus_muscles": muscles,
                "exercises": pick(muscles),
            }
        )

    scene_label = "居家" if target_scene == "home" else "健身房"
    goal_map = {"hypertrophy": "科学增肌", "fat_loss": "减脂塑形", "strength": "力量提升", "maintain": "体成分重组"}
    return {
        "name": f"AI 定制 · {scene_label}{goal_map.get(target_goal, '科学训练')} {len(plan_days)}日分化",
        "description": f"由 RAG 科学教练基于你的身体档案与 {scene_label} 场景定制，兼顾周有效组数与恢复周期。",
        "goal": target_goal,
        "scene": target_scene,
        "level": user.level,
        "days_per_week": len(plan_days),
        "days": plan_days,
    }


def _execute_tool(db: Session, user: UserProfile, name: str, args: dict[str, Any]) -> Any:
    if name == "get_user_fitness_profile":
        return _tool_get_profile(db, user)
    if name == "get_recent_training_summary":
        return _tool_get_recent_training(db, user, int(args.get("days", 7)))
    if name == "search_exercise_library":
        return _tool_search_exercises(
            db,
            muscle=args.get("muscle"),
            scene=args.get("scene"),
            avoid_injury=args.get("avoid_injury"),
        )
    if name == "calculate_nutrition_targets":
        goal = args.get("goal_override") or user.goal
        return calculate_nutrition_targets(
            user.gender, user.weight_kg, user.height_cm, user.age, user.activity_level, goal
        )
    if name == "generate_workout_plan_draft":
        return _tool_generate_plan_draft(
            db,
            user,
            scene=args.get("scene"),
            days_per_week=args.get("days_per_week"),
            goal=args.get("goal"),
        )
    return {"error": f"Unknown tool: {name}"}


async def _run_llm_agent(
    db: Session,
    user: UserProfile,
    message: str,
    citations: list[dict[str, Any]],
) -> tuple[str, list[dict[str, Any]], dict[str, Any] | None]:
    settings = get_settings()
    kb_context = "\n\n".join(
        f"【文献片段 {i+1} | {c['title']} | 来源: {c['source']}】\n{c['content']}"
        for i, c in enumerate(citations)
    )

    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT + (f"\n\n以下是本次检索到的循证知识库内容：\n{kb_context}" if kb_context else ""),
        },
        {"role": "user", "content": message},
    ]

    tool_traces: list[dict[str, Any]] = []
    plan_draft: dict[str, Any] | None = None
    url = settings.llm_base_url.rstrip("/") + "/chat/completions"

    async with httpx.AsyncClient(timeout=45.0) as client:
        for _ in range(4):
            resp = await client.post(
                url,
                headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                json={
                    "model": settings.llm_model,
                    "messages": messages,
                    "tools": TOOL_DEFINITIONS,
                    "temperature": 0.4,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            choice = data["choices"][0]["message"]
            messages.append(choice)

            tool_calls = choice.get("tool_calls") or []
            if not tool_calls:
                return choice.get("content") or "", tool_traces, plan_draft

            for tc in tool_calls:
                fn_name = tc["function"]["name"]
                raw_args = tc["function"].get("arguments") or "{}"
                try:
                    parsed_args = json.loads(raw_args)
                except Exception:
                    parsed_args = {}
                result = _execute_tool(db, user, fn_name, parsed_args)
                if fn_name == "generate_workout_plan_draft" and isinstance(result, dict):
                    plan_draft = result
                tool_traces.append({"tool": fn_name, "args": parsed_args})
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": json.dumps(result, ensure_ascii=False),
                    }
                )

    return "已完成数据查询与分析，请补充你更关注的具体训练细节。", tool_traces, plan_draft


def _run_local_rag_agent(
    db: Session,
    user: UserProfile,
    message: str,
    citations: list[dict[str, Any]],
) -> tuple[str, list[dict[str, Any]], dict[str, Any] | None]:
    """Deterministic local Agentic RAG fallback when no external LLM_API_KEY is configured."""
    msg = message.lower()
    tool_traces: list[dict[str, Any]] = []
    plan_draft: dict[str, Any] | None = None
    sections: list[str] = []

    profile = _tool_get_profile(db, user)
    tool_traces.append({"tool": "get_user_fitness_profile", "args": {}})

    # Intent 1: Injury / Pain / Substitution
    injury_keywords = {"疼", "痛", "不舒服", "拉伤", "伤", "替代", "肩", "膝", "腰"}
    if any(k in msg for k in injury_keywords):
        avoid = "shoulder" if "肩" in msg else ("knee" if "膝" in msg else ("lower_back" if "腰" in msg else None))
        muscle = "chest" if ("卧推" in msg or "胸" in msg) else ("quads" if ("深蹲" in msg or "腿" in msg) else None)
        scene = "home" if ("居家" in msg or "家里" in msg or "哑铃" in msg) else None
        alts = _tool_search_exercises(db, muscle=muscle, scene=scene, avoid_injury=avoid)
        tool_traces.append(
            {"tool": "search_exercise_library", "args": {"muscle": muscle, "scene": scene, "avoid_injury": avoid}}
        )
        alt_lines = "\n".join(f"- **{a['name']}**（器械：{a['equipment']}）— {a['cues'][0] if a['cues'] else '控制离心'}" for a in alts[:4])
        sections.append(
            "⚠️ **安全提示**：如出现急性刺痛、关节肿胀或活动受限，请立即停止引发疼痛的动作并咨询运动医学/物理治疗师。\n\n"
            f"基于动作库为你筛选了更温和的替代动作：\n{alt_lines or '- 建议先降低负荷 20%-30%，改为无痛幅度的孤立控制训练。'}"
        )

    # Intent 2: Nutrition / Diet / Fat loss calories
    if any(k in msg for k in ("吃", "热量", "蛋白", "碳水", "饮食", "减脂", "增肌", "tdee", "bmr")):
        goal_override = "fat_loss" if "减脂" in msg else ("hypertrophy" if "增肌" in msg else None)
        nut = calculate_nutrition_targets(
            user.gender, user.weight_kg, user.height_cm, user.age, user.activity_level, goal_override or user.goal
        )
        tool_traces.append({"tool": "calculate_nutrition_targets", "args": {"goal_override": goal_override}})
        sections.append(
            f"### 🥗 个性化营养目标（基于你当前体重 {user.weight_kg} kg）\n"
            f"- **基础代谢 (BMR)**：{nut['bmr']} kcal | **每日总消耗 (TDEE)**：{nut['tdee']} kcal\n"
            f"- **建议每日摄入**：**{nut['target_calories']} kcal**\n"
            f"- **三大营养素**：蛋白质 **{nut['protein_g']}g** / 碳水 **{nut['carbs_g']}g** / 脂肪 **{nut['fat_g']}g**\n"
            f"- 科学依据：{nut['rationale']}"
        )

    # Intent 3: Review recent training / volume / plateau
    if any(k in msg for k in ("复盘", "周", "组数", "容量", "瓶颈", "停滞", "进步", "数据")):
        summary = _tool_get_recent_training(db, user, days=7)
        tool_traces.append({"tool": "get_recent_training_summary", "args": {"days": 7}})
        if summary["session_count"] == 0:
            sections.append(
                "### 📊 近 7 天训练复盘\n"
                "你近 7 天还没有记录完成的训练课程。建议先完成 1 次训练记录，我将基于你的真实容量、1RM 和肌群有效组数给出精准渐进超负荷建议。"
            )
        else:
            muscles_str = "、".join(
                f"{m}: {info['effective_sets']}组({info['status']})"
                for m, info in list(summary["muscle_weekly_sets"].items())[:5]
            )
            sections.append(
                f"### 📊 近 7 天训练复盘\n"
                f"- 完成训练：**{summary['session_count']} 次** | 总容量：**{summary['total_volume_kg']} kg** | 破 PR：**{summary['pr_count']} 项**\n"
                f"- 肌群有效组数：{muscles_str or '暂无'}\n"
                "- **突破瓶颈建议**：检查主项是否连续 2 周停滞且 RPE ≥ 9；若是，建议采用双渐进（先加次数再加重 2.5kg）或安排 1 周容量减半的减载周（Deload）。"
            )

    # Intent 4: Plan generation
    if any(k in msg for k in ("计划", "安排", "分化", "练几天", "哑铃", "居家", "健身房")):
        scene = "home" if any(k in msg for k in ("居家", "家里", "哑铃", "徒手")) else "gym"
        days = 4 if "4" in msg else (3 if "3" in msg else user.days_per_week)
        goal = "fat_loss" if "减脂" in msg else ("strength" if "力量" in msg else user.goal)
        plan_draft = _tool_generate_plan_draft(db, user, scene=scene, days_per_week=days, goal=goal)
        tool_traces.append(
            {"tool": "generate_workout_plan_draft", "args": {"scene": scene, "days_per_week": days, "goal": goal}}
        )
        day_preview = "\n".join(
            f"- **{d['title']}**：{'、'.join(e['exercise_name'] for e in d['exercises'])}"
            for d in plan_draft["days"]
        )
        sections.append(
            f"### 📋 为你生成了结构化训练计划草案\n"
            f"**{plan_draft['name']}**\n{day_preview}\n\n"
            "👉 你可以直接点击下方卡片的 **「一键导入我的计划」** 立即开始训练。"
        )

    # Append RAG evidence summary
    if citations:
        top = citations[0]
        sections.append(
            f"### 📚 循证运动科学依据（RAG 知识库检索）\n"
            f"**{top['title']}**（来源：{top['source']}）\n"
            f"{top['content']}"
        )
    elif not sections:
        split = profile["recommended_split"]
        sections.append(
            f"你好 {profile['nickname']}！我已读取你的科学档案（目标：`{profile['goal']}`，推荐分化：**{split['split_name']}**）。\n"
            "你可以直接问我：\n"
            "- 「帮我安排一份居家哑铃 4 天减脂塑形计划」\n"
            "- 「帮我复盘本周各肌群有效组数」\n"
            "- 「减脂期每天吃多少热量和蛋白质？」\n"
            "- 「右肩不舒服，卧推有什么替代动作？」"
        )

    return "\n\n".join(sections), tool_traces, plan_draft


async def chat_with_coach(db: Session, user: UserProfile, message: str) -> dict[str, Any]:
    """Main entry point for Agentic RAG Scientific Fitness Coach."""
    citations = await retrieve_knowledge(db, message, top_k=3)
    settings = get_settings()

    mode = "local_rag_agent"
    if settings.llm_api_key:
        try:
            reply, tool_traces, plan_draft = await _run_llm_agent(db, user, message, citations)
            mode = "llm_rag_agent"
        except Exception:
            reply, tool_traces, plan_draft = _run_local_rag_agent(db, user, message, citations)
    else:
        reply, tool_traces, plan_draft = _run_local_rag_agent(db, user, message, citations)

    citation_payload = [
        {
            "title": c["title"],
            "category": c["category"],
            "source": c["source"],
            "score": c["score"],
            "excerpt": c["excerpt"],
        }
        for c in citations
    ]

    db.add(CoachMessage(user_id=user.id, role="user", content=message))
    db.add(
        CoachMessage(
            user_id=user.id,
            role="assistant",
            content=reply,
            citations=citation_payload,
            tool_calls=tool_traces,
            plan_draft=plan_draft,
        )
    )
    db.commit()

    return {
        "reply": reply,
        "mode": mode,
        "citations": citation_payload,
        "tool_calls": tool_traces,
        "plan_draft": plan_draft,
    }
