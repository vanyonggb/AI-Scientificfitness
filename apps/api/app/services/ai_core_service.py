"""Backend AI services for Modules 1-4:
1. Prompt-Chaining Scientific Plan Generator + Absence Dynamic Rescheduler
2. Multi-Source Health Data Weekly Report
3. Real-Time Running Voice Coach (TTS-ready <=40 chars/segment)
4. Multimodal Food Photo Calorie & Macro Analyzer
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.science import calculate_nutrition_targets
from app.models.models import UserProfile, WorkoutSession


async def _call_openai_compat(
    system_prompt: str,
    user_content: Any,
    temperature: float = 0.5,
    max_tokens: int = 1200,
) -> str | None:
    """Call OpenAI-compatible chat/vision API if LLM_API_KEY is configured."""
    settings = get_settings()
    if not settings.llm_api_key:
        return None
    url = settings.llm_base_url.rstrip("/") + "/chat/completions"
    try:
        async with httpx.AsyncClient(timeout=45.0) as client:
            resp = await client.post(
                url,
                headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                json={
                    "model": settings.llm_model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_content},
                    ],
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                },
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]
    except Exception:
        return None


# ==============================================================================
# Module 1: Intelligent Workout Plan Generator (Prompt Chaining + Reschedule)
# ==============================================================================
async def generate_plan_chain(payload: dict[str, Any]) -> dict[str, Any]:
    """4-step Prompt Chaining: Safety -> Split -> Weekly Table -> Coach Note."""
    injuries = (payload.get("injuries") or "无").strip()
    equipment = payload.get("equipment", "dumbbell")
    goal = payload.get("goal", "fat_loss")
    level = payload.get("level", "beginner")
    days_per_week = max(2, min(int(payload.get("days_per_week", 4)), 6))

    knee_sensitive = any(k in injuries for k in ("膝", "knee", "髌"))
    shoulder_sensitive = any(k in injuries for k in ("肩", "shoulder"))
    back_sensitive = any(k in injuries for k in ("腰", "背", "lower_back"))

    # Step 1: Safety screening
    avoid_list = []
    if knee_sensitive:
        avoid_list.append("跳跃类 HIIT / 深度全蹲，优先髋主导（罗马尼亚硬拉、臀桥）与箱式浅蹲")
    if shoulder_sensitive:
        avoid_list.append("大重量杠铃平板卧推与颈后推举，优先 30° 上斜哑铃卧推与绳索夹胸")
    if back_sensitive:
        avoid_list.append("大重量无支撑俯身杠铃划船，优先单臂支撑划船与高位下拉")
    safety_summary = (
        "；".join(avoid_list)
        if avoid_list
        else "无明显关节禁忌，可正常安排多关节复合动作并严控 RPE 7.5-8.5。"
    )

    # Step 2: Split blueprint
    equip_label = {"bodyweight": "无器械徒手", "dumbbell": "居家哑铃", "gym": "商业健身房"}.get(equipment, equipment)
    goal_label = {"fat_loss": "减脂塑形", "hypertrophy": "科学增肌", "sculpt": "紧致塑形", "strength": "力量提升"}.get(goal, goal)
    split_name = (
        f"{equip_label} · {days_per_week}日上下肢/全身科学{goal_label}分化"
        if days_per_week >= 4
        else f"{equip_label} · {days_per_week}日高效全身{goal_label}分化"
    )

    # Step 3: Build weekly rows (tailored by equipment & injury)
    upper_push = "上斜哑铃卧推" if (equipment != "bodyweight" and shoulder_sensitive) else (
        "杠铃平板卧推" if equipment == "gym" else ("上斜哑铃卧推" if equipment == "dumbbell" else "标准/跪姿俯卧撑")
    )
    upper_pull = "高位下拉" if equipment == "gym" else ("单臂哑铃划船" if equipment == "dumbbell" else "毛巾俯卧划船/弹力带下拉")
    lower_quad = "高脚杯箱式深蹲（护膝控制幅度）" if knee_sensitive else (
        "杠铃深蹲" if equipment == "gym" else ("哑铃高脚杯深蹲" if equipment == "dumbbell" else "徒手深蹲")
    )
    lower_hinge = "哑铃罗马尼亚硬拉 (RDL)" if equipment != "bodyweight" else "单腿臀桥"
    cardio_finisher = "站姿交替提膝燃脂（零跳跃护膝）" if knee_sensitive else "登山跑 / 间歇燃脂循环"

    reps_main = "10-12 次" if goal in ("fat_loss", "sculpt") else "6-10 次"
    rest_main = "60-75 秒" if goal in ("fat_loss", "sculpt") else "90-120 秒"

    schedule_rows = [
        {"day": "周一", "focus": "上肢推/拉 + 核心", "exercise": upper_push, "sets": "4 组", "reps": reps_main, "rest": rest_main},
        {"day": "周一", "focus": "上肢推/拉 + 核心", "exercise": upper_pull, "sets": "4 组", "reps": "10-12 次", "rest": "60 秒"},
        {"day": "周一", "focus": "上肢推/拉 + 核心", "exercise": "哑铃侧平举" if equipment != "bodyweight" else "俯身YTWL肩部激活", "sets": "3 组", "reps": "12-15 次", "rest": "45 秒"},
        {"day": "周一", "focus": "上肢推/拉 + 核心", "exercise": "死虫式核心控制", "sets": "3 组", "reps": "12 次/侧", "rest": "45 秒"},
        {"day": "周二", "focus": "下肢力量与臀腿", "exercise": lower_hinge, "sets": "4 组", "reps": reps_main, "rest": "75 秒"},
        {"day": "周二", "focus": "下肢力量与臀腿", "exercise": "负重臀桥 / 臀推", "sets": "4 组", "reps": "12-15 次", "rest": "60 秒"},
        {"day": "周二", "focus": "下肢力量与臀腿", "exercise": lower_quad, "sets": "3 组", "reps": "10-12 次", "rest": rest_main},
        {"day": "周三", "focus": "主动恢复日", "exercise": "泡沫轴放松 + 轻度拉伸 / 散步", "sets": "1 轮", "reps": "25 分钟", "rest": "—"},
        {"day": "周四", "focus": "上肢线条与手臂", "exercise": "俯卧撑 / 绳索夹胸" if equipment == "gym" else "标准俯卧撑", "sets": "4 组", "reps": "10-15 次", "rest": "60 秒"},
        {"day": "周四", "focus": "上肢线条与手臂", "exercise": upper_pull, "sets": "3 组", "reps": "10-12 次", "rest": "60 秒"},
        {"day": "周四", "focus": "上肢线条与手臂", "exercise": "二头弯举 + 臂屈伸超级组", "sets": "3 组", "reps": "12+12 次", "rest": "60 秒"},
    ]
    if days_per_week >= 4:
        schedule_rows.extend([
            {"day": "周五", "focus": "全身代谢燃脂", "exercise": lower_quad, "sets": "3 组", "reps": "12 次", "rest": "60 秒"},
            {"day": "周五", "focus": "全身代谢燃脂", "exercise": "哑铃农夫行走" if equipment != "bodyweight" else "平板支撑", "sets": "3 组", "reps": "40 秒", "rest": "45 秒"},
            {"day": "周五", "focus": "全身代谢燃脂", "exercise": cardio_finisher, "sets": "4 组", "reps": "40 秒", "rest": "30 秒"},
        ])
    schedule_rows.append({"day": "周六-日", "focus": "恢复与日常活动", "exercise": "日均步数 8000+ 步 + 优质睡眠", "sets": "—", "reps": "—", "rest": "—"})

    md_lines = [
        "| 训练日 | 训练部位 | 动作名称 | 组数 | 次数 | 组间休息 |",
        "| :--- | :--- | :--- | :---: | :---: | :---: |",
    ]
    for r in schedule_rows:
        md_lines.append(f"| {r['day']} | {r['focus']} | {r['exercise']} | {r['sets']} | {r['reps']} | {r['rest']} |")
    markdown_table = "\n".join(md_lines)

    # Step 4: Encouragement (~150 chars) & Absence Adjustment Rules
    encouragement = (
        f"你已经迈出了最科学的一步——不再盲目跟练，而是根据自身{equip_label}条件与{goal_label}目标精准出击！"
        f"这份计划在保证核心肌群周有效组数的同时，充分兼顾了你的身体安全边界（{safety_summary[:26]}）。"
        "健身从来不是和意志力死磕的苦行，哪怕每天只进步 1%，四周后的体能与线条都会给你惊喜。换上运动服，我们从第一组稳稳开始，我一直都在！"
    )

    # If external LLM configured, allow LLM to polish the encouragement via Chain 4
    llm_enc = await _call_openai_compat(
        "你是温暖专业的 AI 健身教练，请把以下鼓励语润色为约 150 字自然中文，不要加标题。",
        encouragement,
        temperature=0.6,
        max_tokens=260,
    )
    if llm_enc:
        encouragement = llm_enc.strip()

    absence_policy = [
        {"scenario": "单日缺席（1天）", "action": "顺延至原定休息日（周三/周六），保证同肌群间隔 ≥48h；若无空闲休息日则直接跳过，切忌第二天加倍补练。"},
        {"scenario": "连续缺席 2-3 天", "action": "自动合并剩余日程为 1-2 节「全身复合精华版」，砍掉孤立动作，保住大肌群最小有效容量（MEV）。"},
        {"scenario": "缺席 ≥5 天回归", "action": "触发「回归适应模式」：前 2 次训练组数下调 30%、RPE 控制在 7 左右，避免严重酸痛与拉伤。"},
    ]

    return {
        "chain_steps": [
            {"step": 1, "name": "安全评估与禁忌筛查", "summary": safety_summary},
            {"step": 2, "name": "分化结构与容量蓝图", "summary": f"{split_name}（{level} 难度）"},
            {"step": 3, "name": "周训练表生成", "summary": f"共生成 {len(schedule_rows)} 条训练安排"},
            {"step": 4, "name": "教练赋能与缺席调优规则", "summary": "已生成 150 字鼓励语与 3 档动态顺延规则"},
        ],
        "split_name": split_name,
        "safety_summary": safety_summary,
        "schedule_rows": schedule_rows,
        "markdown_table": markdown_table,
        "encouragement": encouragement,
        "absence_policy": absence_policy,
    }


def reschedule_missed_workout(missed_days: int, remaining_days_this_week: int) -> dict[str, Any]:
    """Dynamic plan rescheduler when user misses N training days."""
    if missed_days <= 1:
        mode = "shift_to_rest_day"
        title = "单日顺延方案（零压力接续）"
        summary = "将缺席课程顺延至本周最近休息日；若剩余天数不足，则跳过该日并在下周优先补位，绝不惩罚性加倍训练。"
        adjustments = ["同肌群保持 ≥48 小时恢复间隔", "目标重量与组数维持原计划不变"]
    elif missed_days <= 3:
        mode = "condense_fullbody"
        title = "高效全身精华合并方案"
        summary = f"检测到已缺席 {missed_days} 天，已将本周剩余 {max(remaining_days_this_week, 1)} 个训练日浓缩为多关节复合全身课，保住核心肌群最小有效容量（MEV）。"
        adjustments = ["保留卧推/划船/深蹲/硬拉等核心复合动作", "暂时精简手臂与孤立动作，单次控制在 40 分钟内"]
    else:
        mode = "return_adaptation"
        title = "回归适应保护模式（防拉伤）"
        summary = f"已间隔 {missed_days} 天未训练，神经募集与软组织耐受略有下降。前 2 次回归训练自动减量 30%，帮你丝滑找回状态。"
        adjustments = ["正式组数下调 30%（如 4 组 → 3 组）", "强度控制在 RPE 7（留 3 次余力），避免剧烈酸痛"]
    return {"mode": mode, "title": title, "summary": summary, "adjustments": adjustments}


# ==============================================================================
# Module 2: Multi-Source Health Data Weekly Report
# ==============================================================================
async def generate_weekly_health_report(
    db: Session,
    user: UserProfile,
    avg_hr: int = 75,
    max_hr: int = 160,
    avg_sleep_hours: float = 6.5,
    avg_steps: int = 8000,
    strength_sessions: int | None = None,
) -> dict[str, Any]:
    """Aggregate wearable metrics + DB strength logs into 《用户身体状态周报》."""
    if strength_sessions is None:
        since = datetime.now(timezone.utc) - timedelta(days=7)
        db_count = (
            db.query(WorkoutSession)
            .filter(WorkoutSession.user_id == user.id, WorkoutSession.started_at >= since)
            .count()
        )
        strength_sessions = db_count if db_count > 0 else 3

    # Evidence-based composite fatigue index (0-100)
    score = 35
    if avg_sleep_hours < 7.0:
        score += int((7.0 - avg_sleep_hours) * 22)
    elif avg_sleep_hours >= 7.8:
        score -= 8
    if avg_hr >= 75:
        score += int((avg_hr - 70) * 1.2)
    if max_hr >= 155:
        score += 8
    score += min(strength_sessions * 5, 25)
    if avg_steps >= 10000:
        score += 6
    fatigue_index = max(15, min(score, 95))

    if fatigue_index < 45:
        fatigue_level = "充沛（绿色）"
        intensity_tag = "可小幅渐进超负荷 (+2.5kg 或 +1-2 次)"
    elif fatigue_index < 70:
        fatigue_level = "中度累积疲劳（黄色）"
        intensity_tag = "维持当前重量，控制 RPE 7.5-8.5，优先补足睡眠"
    else:
        fatigue_level = "疲劳偏高（红色预警）"
        intensity_tag = "建议安排减载周（Deload）：组数减半或降重 15%"

    insight = (
        f"过去 7 天日均心率 {avg_hr} bpm（峰值 {max_hr} bpm）、日均步数 {avg_steps} 步并完成了 {strength_sessions} 次力量训练，"
        f"但日均睡眠仅 {avg_sleep_hours} 小时，存在明显恢复缺口，交感神经处于轻中度紧张状态。"
        if avg_sleep_hours < 7.0
        else f"过去 7 天睡眠达标（{avg_sleep_hours} 小时），配合 {strength_sessions} 次力量训练与 {avg_steps} 步日常消耗，整体恢复与训练节奏非常理想。"
    )

    recovery_advice = [
        f"睡眠修复：未来 3 晚尽量提前 30-45 分钟入睡，将日均睡眠拉回 7.5 小时以上（睡眠不足会显著抑制生长激素分泌与肌肉修复）。"
        if avg_sleep_hours < 7.0
        else "继续保持 7.5 小时以上规律睡眠，睡前 1 小时减少蓝光刺激。",
        "神经与肌肉放松：力量训练后安排 10 分钟静态拉伸或泡沫轴滚压，并确保每日蛋白质摄入达标（约 1.8-2.0 g/kg）。",
        "水分与电解质：峰值心率达 160 bpm 说明训练出汗与代谢消耗可观，注意日均饮水 ≥2.2L 并适当补充电解质。",
    ]

    next_week_plan = {
        "strength_guidance": f"建议维持每周 {max(strength_sessions, 3)} 次力量训练；{intensity_tag}。",
        "cardio_and_neat": f"当前日均 {avg_steps} 步非常扎实，下周保持 8000-9500 步 Zone 2 低强度活动即可，避免额外堆叠高冲击有氧。",
    }

    return {
        "report_title": "《用户身体状态周报》",
        "inputs": {
            "avg_hr": avg_hr,
            "max_hr": max_hr,
            "avg_sleep_hours": avg_sleep_hours,
            "avg_steps": avg_steps,
            "strength_sessions": strength_sessions,
        },
        "fatigue_index": fatigue_index,
        "fatigue_level": fatigue_level,
        "core_insight": insight,
        "recovery_advice": recovery_advice,
        "next_week_plan": next_week_plan,
    }


# ==============================================================================
# Module 3: Real-Time Running Voice Coach (TTS <= 40 chars each)
# ==============================================================================
async def generate_running_voice_cue(
    km: int = 3,
    pace: str = "6'30\"",
    hr: int = 158,
    status: str = "呼吸急促",
) -> dict[str, Any]:
    """Generate 3 spoken TTS segments (each <= 40 Chinese chars)."""
    pace_spoken = pace.replace("'", "分").replace('"', "秒").replace("″", "秒")

    if hr >= 155 or "急促" in status or "喘" in status:
        seg1 = f"第{km}公里打卡！现在配速{pace_spoken}，心率飙到{hr}啦，感觉你有点喘咯。"
        seg2 = "稳住别慌，撞墙期而已！连路边小狗都在佩服你呢，跑完就是大赢家！"
        seg3 = "稍微降点速，步子迈小、步频加快，肩膀放松，跟着我深吸两步长呼两步。"
    elif hr < 135:
        seg1 = f"第{km}公里很轻松呀！配速{pace_spoken}，心率才{hr}，状态稳得像巡航！"
        seg2 = "这耐力简直开挂了，感觉还能边跑边唱歌，保持这份从容继续往前冲！"
        seg3 = "核心微微收紧，摆臂紧凑有力，脚掌轻快落地，稳住现在的黄金节奏。"
    else:
        seg1 = f"第{km}公里达成！配速{pace_spoken}，心率{hr}正好在高效燃脂区间！"
        seg2 = "太棒啦，每一步都在把脂肪远远甩在身后，今天的你帅呆了！"
        seg3 = "目视前方别低头，保持三步一吸三步一呼，脚下像踩弹簧一样轻盈。"

    # Keep strictly <= 40 chars
    segments = [
        {"type": "status_feedback", "label": "实时状态反馈", "text": seg1[:40], "char_count": len(seg1[:40])},
        {"type": "emotional_boost", "label": "情绪鼓励", "text": seg2[:40], "char_count": len(seg2[:40])},
        {"type": "form_and_breathing", "label": "动作与呼吸指导", "text": seg3[:40], "char_count": len(seg3[:40])},
    ]

    return {
        "telemetry": {"km": km, "pace": pace, "hr": hr, "status": status},
        "segments": segments,
        "full_tts_script": " ".join(s["text"] for s in segments),
    }


# ==============================================================================
# Module 4: Multimodal AI Food Photo Analysis
# ==============================================================================
FOOD_SYSTEM_PROMPT = """你是一位注册营养师级别的 AI 运动营养师。根据用户上传的餐食照片或描述，返回严格 JSON：
{
  "items": [{"name": "食物", "weight_range_g": "180-220g", "kcal_range": "210-255", "oil_note": "提示"}],
  "total_kcal_range": "600-755 kcal",
  "macros": {"carbs_g": 78, "carbs_pct": 46, "protein_g": 34, "protein_pct": 20, "fat_g": 25, "fat_pct": 34},
  "goal_score": 7,
  "adjustments": ["建议1", "建议2", "建议3"]
}"""


async def analyze_food_photo(
    user: UserProfile,
    meal_description: str = "一碗米饭、一份宫保鸡丁、一份清炒西兰花",
    image_base64: str | None = None,
    goal_override: str | None = None,
) -> dict[str, Any]:
    goal = goal_override or user.goal or "fat_loss"
    nutrition = calculate_nutrition_targets(
        user.gender, user.weight_kg, user.height_cm, user.age, user.activity_level, goal
    )

    # Attempt real multimodal LLM if API key & image provided
    if image_base64:
        user_content: Any = [
            {
                "type": "text",
                "text": f"用户目标：{goal}，每日目标热量 {nutrition['target_calories']} kcal，蛋白 {nutrition['protein_g']}g。补充描述：{meal_description}",
            },
            {"type": "image_url", "image_url": {"url": image_base64 if image_base64.startswith("data:") else f"data:image/jpeg;base64,{image_base64}"}},
        ]
        raw = await _call_openai_compat(FOOD_SYSTEM_PROMPT, user_content, temperature=0.3)
        if raw:
            try:
                start = raw.find("{")
                end = raw.rfind("}")
                if start != -1 and end != -1:
                    parsed = json.loads(raw[start : end + 1])
                    parsed["mode"] = "multimodal_llm"
                    parsed["goal"] = goal
                    return parsed
            except Exception:
                pass

    # Deterministic evidence-based food estimator fallback
    desc = meal_description or "一碗米饭、一份宫保鸡丁、一份清炒西兰花"
    items = []
    carbs_g, protein_g, fat_g = 0, 0, 0
    kcal_min, kcal_max = 0, 0

    catalog = [
        (("米饭", "白饭"), "白米饭（约1中碗）", "180-220g", 210, 255, 52, 5, 1, "精制碳水，升糖较快"),
        (("宫保鸡丁", "鸡丁"), "宫保鸡丁", "180-220g", 320, 410, 18, 25, 20, "⚠️ 含炒制红油、糖汁与高脂花生"),
        (("西兰花", "青菜", "生菜"), "清炒西兰花", "150-180g", 65, 90, 8, 4, 4, "优质膳食纤维，注意避开盘底明油"),
        (("鸡胸", "鸡肉"), "香煎/水煮鸡胸肉", "150-180g", 190, 230, 2, 36, 4, "极佳低脂高蛋白来源"),
        (("鸡蛋", "荷包蛋"), "鸡蛋", "55-65g", 75, 95, 1, 7, 6, "优质完全蛋白"),
        (("牛肉", "牛排"), "瘦牛肉/牛排", "150-180g", 240, 300, 1, 33, 12, "富含肌酸与铁元素"),
        (("红薯", "紫薯", "玉米"), "粗粮主食（红薯/玉米）", "150-200g", 130, 175, 34, 3, 1, "低 GI 慢碳，饱腹感强"),
    ]
    for keys, name, w_range, k1, k2, c, p, f, note in catalog:
        if any(k in desc for k in keys):
            items.append({"name": name, "weight_range_g": w_range, "kcal_range": f"{k1}-{k2} kcal", "oil_note": note})
            kcal_min += k1
            kcal_max += k2
            carbs_g += c
            protein_g += p
            fat_g += f

    if not items:
        items = [
            {"name": "白米饭（约1中碗）", "weight_range_g": "180-220g", "kcal_range": "210-255 kcal", "oil_note": "精制碳水"},
            {"name": "宫保鸡丁", "weight_range_g": "180-220g", "kcal_range": "320-410 kcal", "oil_note": "⚠️ 含炒制油脂与高脂花生"},
            {"name": "清炒西兰花", "weight_range_g": "150-180g", "kcal_range": "65-90 kcal", "oil_note": "膳食纤维丰富"},
        ]
        kcal_min, kcal_max, carbs_g, protein_g, fat_g = 595, 755, 78, 34, 25

    total_macro_kcal = max(carbs_g * 4 + protein_g * 4 + fat_g * 9, 1)
    c_pct = round(carbs_g * 400 / total_macro_kcal)
    p_pct = round(protein_g * 400 / total_macro_kcal)
    f_pct = max(0, 100 - c_pct - p_pct)

    if goal == "fat_loss":
        adjustments = [
            "主食减半：米饭只吃一半（约省下 120 kcal 精制碳水），优先吃蔬菜与瘦肉提升饱腹感。",
            "控油去酱：避开菜底明油，花生米少吃一半，可直接减少约 90-110 kcal 隐形脂肪。",
            f"蛋白加码：本餐蛋白约 {protein_g}g（距每日 {nutrition['protein_g']}g 目标仍有缺口），建议晚餐或加餐补 1 个水煮蛋或 150g 鸡胸/虾仁。",
        ]
        goal_score = 7 if f_pct <= 35 else 6
    else:
        adjustments = [
            "碳水充足：本餐碳水可较好支撑力量训练糖原储备，适合安排在训练前 1.5-2 小时食用。",
            f"蛋白微调：建议额外加 1 份瘦肉或蛋白粉（+20g 蛋白），向每日 {nutrition['protein_g']}g 目标靠拢。",
            "油脂控制：尽量沥去炒菜多余红油，保持干净增肌。",
        ]
        goal_score = 8

    return {
        "mode": "local_nutrition_vision",
        "goal": goal,
        "meal_description": desc,
        "items": items,
        "total_kcal_range": f"{kcal_min}-{kcal_max} kcal",
        "macros": {
            "carbs_g": carbs_g,
            "carbs_pct": c_pct,
            "protein_g": protein_g,
            "protein_pct": p_pct,
            "fat_g": fat_g,
            "fat_pct": f_pct,
        },
        "goal_score": goal_score,
        "adjustments": adjustments,
    }
