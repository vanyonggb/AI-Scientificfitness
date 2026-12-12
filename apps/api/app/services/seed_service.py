"""Seed initial scientific exercises (free-exercise-db compatible), plan templates, and KB."""

from __future__ import annotations

from datetime import date, timedelta
from sqlalchemy.orm import Session

from app.models.models import (
    BodyMetric,
    Exercise,
    PlanDay,
    PlanExercise,
    UserProfile,
    WorkoutPlan,
)
from app.services.rag_service import index_knowledge_base_sync

# Curated bilingual exercise dataset structured identically to yuhonas/free-exercise-db
SEED_EXERCISES = [
    # Chest
    {
        "code": "barbell_bench_press",
        "name": "杠铃平板卧推",
        "name_en": "Barbell Bench Press",
        "primary_muscle": "chest",
        "secondary_muscles": ["triceps", "shoulders"],
        "equipment": "barbell",
        "scene": "gym",
        "category": "compound",
        "difficulty": "intermediate",
        "cues": ["肩胛骨收紧下沉贴紧卧推凳", "下放至胸骨下沿轻触，小臂保持垂直地面", "双脚踩实地面提供下肢驱动"],
        "common_mistakes": ["大臂过度外展呈90度压迫肩峰", "臀部离凳过度反弓"],
        "breathing": "下放前吸气核心憋压（瓦氏呼吸），推起过粘滞点呼气",
        "contraindications": ["shoulder"],
    },
    {
        "code": "dumbbell_incline_press",
        "name": "上斜哑铃卧推",
        "name_en": "Incline Dumbbell Press",
        "primary_muscle": "chest",
        "secondary_muscles": ["shoulders", "triceps"],
        "equipment": "dumbbell",
        "scene": "both",
        "category": "compound",
        "difficulty": "beginner",
        "cues": ["凳角调至 30°，大臂与躯干呈 45°-60°", "底部充分拉伸上胸，顶峰不过度碰撞哑铃"],
        "common_mistakes": ["凳角过高（>45°）导致前束代偿过多"],
        "breathing": "下放吸气，推起呼气",
        "contraindications": [],
    },
    {
        "code": "push_up",
        "name": "标准俯卧撑",
        "name_en": "Push-Up",
        "primary_muscle": "chest",
        "secondary_muscles": ["triceps", "shoulders", "core"],
        "equipment": "bodyweight",
        "scene": "home",
        "category": "compound",
        "difficulty": "beginner",
        "cues": ["从头到脚保持一条直线，核心与臀部收紧", "手肘向斜后方约 45° 屈曲，胸部接近地面"],
        "common_mistakes": ["塌腰或翘臀", "半程草草完成"],
        "breathing": "下放吸气，撑起呼气",
        "contraindications": [],
    },
    {
        "code": "cable_chest_fly",
        "name": "龙门架夹胸",
        "name_en": "Cable Chest Fly",
        "primary_muscle": "chest",
        "secondary_muscles": ["shoulders"],
        "equipment": "cable",
        "scene": "gym",
        "category": "isolation",
        "difficulty": "beginner",
        "cues": ["微屈手肘锁定角度，想象环抱大树", "顶峰收缩停留 1 秒，离心慢放 2-3 秒"],
        "common_mistakes": ["借用上身大幅前后晃动"],
        "breathing": "夹拢呼气，打开吸气",
        "contraindications": [],
    },
    # Back
    {
        "code": "lat_pulldown",
        "name": "高位下拉",
        "name_en": "Lat Pulldown",
        "primary_muscle": "back",
        "secondary_muscles": ["biceps"],
        "equipment": "cable",
        "scene": "gym",
        "category": "compound",
        "difficulty": "beginner",
        "cues": ["先沉肩启动，再用手肘向下向后拉至锁骨上方", "躯干微后倾约 15°，保持稳定"],
        "common_mistakes": ["耸肩拉拽，手臂过度发力代偿"],
        "breathing": "下拉呼气，还原吸气",
        "contraindications": [],
    },
    {
        "code": "dumbbell_single_arm_row",
        "name": "单臂哑铃划船",
        "name_en": "One-Arm Dumbbell Row",
        "primary_muscle": "back",
        "secondary_muscles": ["biceps", "core"],
        "equipment": "dumbbell",
        "scene": "both",
        "category": "compound",
        "difficulty": "beginner",
        "cues": ["背部挺直，哑铃沿弧线拉向髋部口袋方向", "底部允许肩胛骨自然前伸充分拉伸背阔肌"],
        "common_mistakes": ["垂直向上耸肩提拉", "下背圆弧塌陷"],
        "breathing": "拉起呼气，下放吸气",
        "contraindications": [],
    },
    {
        "code": "barbell_bent_over_row",
        "name": "杠铃俯身划船",
        "name_en": "Barbell Bent-Over Row",
        "primary_muscle": "back",
        "secondary_muscles": ["biceps", "hamstrings", "core"],
        "equipment": "barbell",
        "scene": "gym",
        "category": "compound",
        "difficulty": "intermediate",
        "cues": ["髋铰链俯身约 45°，核心绷紧锁住腰椎中立", "杠铃贴大腿拉向肚脐附近"],
        "common_mistakes": ["弯腰驼背", "过度借惯性甩起"],
        "breathing": "拉起呼气，下放吸气",
        "contraindications": ["lower_back"],
    },
    # Shoulders
    {
        "code": "dumbbell_overhead_press",
        "name": "坐姿哑铃推举",
        "name_en": "Seated Dumbbell Shoulder Press",
        "primary_muscle": "shoulders",
        "secondary_muscles": ["triceps"],
        "equipment": "dumbbell",
        "scene": "both",
        "category": "compound",
        "difficulty": "beginner",
        "cues": ["大臂置于肩胛平面（略向前收 20°-30°）", "推至头顶时核心收紧，不顶腰"],
        "common_mistakes": ["过度反弓腰椎变成上斜卧推"],
        "breathing": "推起呼气，下放吸气",
        "contraindications": ["shoulder"],
    },
    {
        "code": "dumbbell_lateral_raise",
        "name": "哑铃侧平举",
        "name_en": "Dumbbell Lateral Raise",
        "primary_muscle": "shoulders",
        "secondary_muscles": [],
        "equipment": "dumbbell",
        "scene": "both",
        "category": "isolation",
        "difficulty": "beginner",
        "cues": ["躯干微前倾 10°，手肘微屈向斜前方 30° 抬起至与肩平齐", "意念引导肘部带动，保持沉肩"],
        "common_mistakes": ["重量过大耸肩借力，斜方肌过度代偿"],
        "breathing": "抬起呼气，慢放吸气",
        "contraindications": [],
    },
    # Quads & Glutes
    {
        "code": "barbell_back_squat",
        "name": "杠铃深蹲",
        "name_en": "Barbell Back Squat",
        "primary_muscle": "quads",
        "secondary_muscles": ["glutes", "hamstrings", "core"],
        "equipment": "barbell",
        "scene": "gym",
        "category": "compound",
        "difficulty": "intermediate",
        "cues": ["双脚与肩同宽略外展，膝盖沿脚尖方向下蹲", "吸气核心 360° 充气收紧，蹲至髋低于膝盖水平"],
        "common_mistakes": ["膝盖内扣", "脚后跟离地或底部严重眨眼（骨盆翻转）"],
        "breathing": "下蹲前吸气憋压，起身过半呼气",
        "contraindications": ["knee", "lower_back"],
    },
    {
        "code": "goblet_squat",
        "name": "哑铃高脚杯深蹲",
        "name_en": "Dumbbell Goblet Squat",
        "primary_muscle": "quads",
        "secondary_muscles": ["glutes", "core"],
        "equipment": "dumbbell",
        "scene": "both",
        "category": "compound",
        "difficulty": "beginner",
        "cues": ["双手捧哑铃贴近胸前，保持上身直立下蹲", "下蹲到底时手肘可轻触膝盖内侧辅助打开髋部"],
        "common_mistakes": ["哑铃离身体太远导致腰部疲劳"],
        "breathing": "下蹲吸气，站起呼气",
        "contraindications": [],
    },
    {
        "code": "bulgarian_split_squat",
        "name": "保加利亚分腿蹲",
        "name_en": "Bulgarian Split Squat",
        "primary_muscle": "quads",
        "secondary_muscles": ["glutes", "hamstrings"],
        "equipment": "dumbbell",
        "scene": "both",
        "category": "compound",
        "difficulty": "intermediate",
        "cues": ["前脚稳稳踩实，重心 80% 在前腿", "身体略微前倾更偏臀部，保持直立更偏股四头"],
        "common_mistakes": ["后脚过度发力蹬地", "骨盆左右歪斜"],
        "breathing": "下蹲吸气，蹬起呼气",
        "contraindications": ["knee"],
    },
    # Hamstrings & Glutes
    {
        "code": "romanian_deadlift",
        "name": "罗马尼亚硬拉 (RDL)",
        "name_en": "Romanian Deadlift",
        "primary_muscle": "hamstrings",
        "secondary_muscles": ["glutes", "back"],
        "equipment": "dumbbell",
        "scene": "both",
        "category": "compound",
        "difficulty": "beginner",
        "cues": ["微屈膝固定角度，屈髋向后推臀，重物贴紧大腿前侧下滑", "感到腘绳肌强烈拉伸（约小腿中上段）即夹臀起身"],
        "common_mistakes": ["变成下蹲膝盖前移过多", "下放过低导致圆腰"],
        "breathing": "下放吸气，顶髋起身呼气",
        "contraindications": ["lower_back"],
    },
    {
        "code": "glute_bridge",
        "name": "臀桥 / 哑铃臀推",
        "name_en": "Glute Bridge / Hip Thrust",
        "primary_muscle": "glutes",
        "secondary_muscles": ["hamstrings", "core"],
        "equipment": "bodyweight",
        "scene": "both",
        "category": "compound",
        "difficulty": "beginner",
        "cues": ["收紧肋骨避免顶腰，脚后跟发力将髋部顶至肩-髋-膝成直线", "顶峰用力夹紧臀部停留 1-2 秒"],
        "common_mistakes": ["过度伸展腰椎导致下背酸痛"],
        "breathing": "顶起呼气，下放吸气",
        "contraindications": [],
    },
    # Arms
    {
        "code": "dumbbell_bicep_curl",
        "name": "哑铃弯举",
        "name_en": "Dumbbell Bicep Curl",
        "primary_muscle": "biceps",
        "secondary_muscles": [],
        "equipment": "dumbbell",
        "scene": "both",
        "category": "isolation",
        "difficulty": "beginner",
        "cues": ["大臂夹紧身体两侧保持固定，仅肘关节屈曲", "下放控制 2 秒不完全甩直"],
        "common_mistakes": ["前后晃动腰部借力"],
        "breathing": "弯举呼气，下放吸气",
        "contraindications": [],
    },
    {
        "code": "tricep_rope_pushdown",
        "name": "绳索臂屈伸",
        "name_en": "Tricep Rope Pushdown",
        "primary_muscle": "triceps",
        "secondary_muscles": [],
        "equipment": "cable",
        "scene": "gym",
        "category": "isolation",
        "difficulty": "beginner",
        "cues": ["大臂贴紧体侧固定，下压到底向两侧略微撕开绳索"],
        "common_mistakes": ["肩部随重量上下晃动"],
        "breathing": "下压呼气，还原吸气",
        "contraindications": [],
    },
    {
        "code": "dumbbell_overhead_tricep_ext",
        "name": "颈后哑铃臂屈伸",
        "name_en": "Overhead Dumbbell Tricep Extension",
        "primary_muscle": "triceps",
        "secondary_muscles": [],
        "equipment": "dumbbell",
        "scene": "both",
        "category": "isolation",
        "difficulty": "beginner",
        "cues": ["双手托住哑铃一端举过头顶，手肘朝前不外扩，充分拉伸肱三头长头"],
        "common_mistakes": ["手肘过度向两侧张开"],
        "breathing": "伸直呼气，下放吸气",
        "contraindications": [],
    },
    # Core & Conditioning
    {
        "code": "plank",
        "name": "死虫式 / 平板支撑",
        "name_en": "Plank & Dead Bug",
        "primary_muscle": "core",
        "secondary_muscles": ["shoulders"],
        "equipment": "bodyweight",
        "scene": "both",
        "category": "isolation",
        "difficulty": "beginner",
        "cues": ["骨盆微微后倾，下背部贴紧或保持中立，持续深呼吸不憋气"],
        "common_mistakes": ["塌腰导致腰椎压力过大"],
        "breathing": "均匀腹式呼吸",
        "contraindications": [],
    },
    {
        "code": "mountain_climber",
        "name": "登山跑（居家代谢燃脂）",
        "name_en": "Mountain Climbers",
        "primary_muscle": "core",
        "secondary_muscles": ["quads", "shoulders"],
        "equipment": "bodyweight",
        "scene": "home",
        "category": "cardio",
        "difficulty": "beginner",
        "cues": ["双手撑地位于肩部正下方，交替快速提膝向胸口，保持臀部不大幅上下起伏"],
        "common_mistakes": ["臀部翘得过高失去核心张力"],
        "breathing": "节奏均匀呼吸",
        "contraindications": [],
    },
]


def get_or_create_demo_user(db: Session) -> UserProfile:
    user = db.query(UserProfile).filter(UserProfile.openid == "demo-user").first()
    if not user:
        user = UserProfile(
            openid="demo-user",
            nickname="科学训练者",
            gender="male",
            age=26,
            height_cm=176.0,
            weight_kg=72.5,
            body_fat_pct=18.5,
            activity_level="moderate",
            goal="hypertrophy",
            level="beginner",
            equipment="commercial_gym",
            days_per_week=4,
            injuries="",
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


FREE_EXERCISE_DB_CDN = "https://cdn.jsdelivr.net/gh/yuhonas/free-exercise-db@main/exercises"

# Verified 2-frame (start 0.jpg + peak 1.jpg) open-source illustrations from yuhonas/free-exercise-db (Unlicense)
EXERCISE_MEDIA_MAP: dict[str, tuple[list[str], str]] = {
    "barbell_bench_press": (["Barbell_Bench_Press_-_Medium_Grip/0.jpg", "Barbell_Bench_Press_-_Medium_Grip/1.jpg"], "3-1-1-0"),
    "dumbbell_incline_press": (["Incline_Dumbbell_Press/0.jpg", "Incline_Dumbbell_Press/1.jpg"], "3-1-1-0"),
    "push_up": (["Pushups/0.jpg", "Pushups/1.jpg"], "2-1-1-0"),
    "cable_chest_fly": (["Cable_Crossover/0.jpg", "Cable_Crossover/1.jpg"], "3-0-1-1"),
    "lat_pulldown": (["Wide-Grip_Lat_Pulldown/0.jpg", "Wide-Grip_Lat_Pulldown/1.jpg"], "3-0-1-1"),
    "dumbbell_single_arm_row": (["One-Arm_Dumbbell_Row/0.jpg", "One-Arm_Dumbbell_Row/1.jpg"], "2-1-1-1"),
    "barbell_bent_over_row": (["Bent_Over_Barbell_Row/0.jpg", "Bent_Over_Barbell_Row/1.jpg"], "2-0-1-1"),
    "dumbbell_overhead_press": (["Dumbbell_Shoulder_Press/0.jpg", "Dumbbell_Shoulder_Press/1.jpg"], "3-0-1-0"),
    "dumbbell_lateral_raise": (["Side_Lateral_Raise/0.jpg", "Side_Lateral_Raise/1.jpg"], "3-0-1-1"),
    "barbell_back_squat": (["Barbell_Squat/0.jpg", "Barbell_Squat/1.jpg"], "3-1-1-0"),
    "goblet_squat": (["Goblet_Squat/0.jpg", "Goblet_Squat/1.jpg"], "3-1-1-0"),
    "bulgarian_split_squat": (["Split_Squat_with_Dumbbells/0.jpg", "Split_Squat_with_Dumbbells/1.jpg"], "3-1-1-0"),
    "romanian_deadlift": (["Romanian_Deadlift/0.jpg", "Romanian_Deadlift/1.jpg"], "3-1-1-0"),
    "glute_bridge": (["Barbell_Glute_Bridge/0.jpg", "Barbell_Glute_Bridge/1.jpg"], "2-0-1-2"),
    "dumbbell_bicep_curl": (["Dumbbell_Bicep_Curl/0.jpg", "Dumbbell_Bicep_Curl/1.jpg"], "3-0-1-1"),
    "tricep_rope_pushdown": (["Triceps_Pushdown_-_Rope_Attachment/0.jpg", "Triceps_Pushdown_-_Rope_Attachment/1.jpg"], "2-0-1-1"),
    "dumbbell_overhead_tricep_ext": (["Standing_Dumbbell_Triceps_Extension/0.jpg", "Standing_Dumbbell_Triceps_Extension/1.jpg"], "3-1-1-0"),
    "plank": (["Plank/0.jpg", "Plank/1.jpg"], "等长静态保持"),
    "mountain_climber": (["Mountain_Climbers/0.jpg", "Mountain_Climbers/1.jpg"], "高频交替控制"),
}


def seed_all(db: Session) -> None:
    """Idempotent seed for user, exercises, plan templates, metrics, and RAG KB."""
    user = get_or_create_demo_user(db)

    # 1. Seed Exercises & Backfill Open-Source Images/Tempo
    existing_map = {ex.code: ex for ex in db.query(Exercise).all()}
    for item in SEED_EXERCISES:
        rel_imgs, tempo = EXERCISE_MEDIA_MAP.get(item["code"], ([], "3-1-1-0"))
        full_imgs = [f"{FREE_EXERCISE_DB_CDN}/{p}" for p in rel_imgs]
        if item["code"] not in existing_map:
            db.add(Exercise(**item, images=full_imgs, tempo=tempo))
        else:
            ex = existing_map[item["code"]]
            if not ex.images and full_imgs:
                ex.images = full_imgs
            if not ex.tempo:
                ex.tempo = tempo
    db.commit()

    ex_map = {ex.code: ex for ex in db.query(Exercise).all()}

    # 2. Seed Scientific Templates (Both Gym & Home)
    if db.query(WorkoutPlan).filter(WorkoutPlan.is_template == True).count() == 0:  # noqa: E712
        templates = [
            {
                "name": "健身房 · 经典上下肢 4 日科学增肌 (Upper/Lower)",
                "description": "兼顾大重量复合力量与孤立容量，每肌群每周 2 次高质量刺激，适合新手进阶与中阶增肌。",
                "goal": "hypertrophy",
                "scene": "gym",
                "level": "intermediate",
                "days_per_week": 4,
                "is_active": True,
                "days": [
                    ("Day 1 上肢力量 A", ["chest", "back", "shoulders", "triceps"], [
                        ("barbell_bench_press", 4, "6-8", 8.0, 120),
                        ("barbell_bent_over_row", 4, "8-10", 8.0, 90),
                        ("dumbbell_overhead_press", 3, "8-12", 8.0, 90),
                        ("tricep_rope_pushdown", 3, "10-15", 8.5, 60),
                    ]),
                    ("Day 2 下肢力量 A", ["quads", "hamstrings", "glutes", "core"], [
                        ("barbell_back_squat", 4, "6-8", 8.0, 150),
                        ("romanian_deadlift", 3, "8-10", 8.0, 120),
                        ("bulgarian_split_squat", 3, "10-12", 8.0, 90),
                        ("plank", 3, "45-60", 8.0, 60),
                    ]),
                    ("Day 3 上肢容量 B", ["chest", "back", "shoulders", "biceps"], [
                        ("dumbbell_incline_press", 4, "8-12", 8.0, 90),
                        ("lat_pulldown", 4, "8-12", 8.0, 90),
                        ("cable_chest_fly", 3, "12-15", 8.5, 60),
                        ("dumbbell_lateral_raise", 4, "12-15", 8.5, 60),
                        ("dumbbell_bicep_curl", 3, "10-12", 8.5, 60),
                    ]),
                    ("Day 4 下肢塑形 B", ["glutes", "quads", "hamstrings", "core"], [
                        ("goblet_squat", 4, "10-12", 8.0, 90),
                        ("glute_bridge", 4, "12-15", 8.5, 75),
                        ("romanian_deadlift", 3, "10-12", 8.0, 90),
                        ("plank", 3, "45-60", 8.0, 60),
                    ]),
                ],
            },
            {
                "name": "居家 · 哑铃/徒手 4 日减脂塑形计划",
                "description": "仅需一对可调哑铃与瑜伽垫，结合抗阻保肌与代谢循环，高效燃脂不掉肌肉。",
                "goal": "fat_loss",
                "scene": "home",
                "level": "beginner",
                "days_per_week": 4,
                "is_active": False,
                "days": [
                    ("Day 1 居家上肢塑形", ["chest", "back", "shoulders", "core"], [
                        ("push_up", 4, "10-15", 8.0, 60),
                        ("dumbbell_single_arm_row", 4, "10-12", 8.0, 60),
                        ("dumbbell_lateral_raise", 3, "12-15", 8.5, 45),
                        ("mountain_climber", 3, "30-45", 8.5, 45),
                    ]),
                    ("Day 2 居家臀腿燃脂", ["quads", "glutes", "hamstrings", "core"], [
                        ("goblet_squat", 4, "12-15", 8.0, 60),
                        ("romanian_deadlift", 4, "10-12", 8.0, 60),
                        ("glute_bridge", 3, "15-20", 8.5, 45),
                        ("plank", 3, "45-60", 8.0, 45),
                    ]),
                    ("Day 3 居家上肢线条", ["chest", "back", "biceps", "triceps"], [
                        ("dumbbell_incline_press", 3, "10-12", 8.0, 60),
                        ("dumbbell_single_arm_row", 3, "10-12", 8.0, 60),
                        ("dumbbell_bicep_curl", 3, "12-15", 8.5, 45),
                        ("dumbbell_overhead_tricep_ext", 3, "12-15", 8.5, 45),
                    ]),
                    ("Day 4 居家全身代谢", ["quads", "chest", "core"], [
                        ("bulgarian_split_squat", 3, "10-12", 8.0, 60),
                        ("push_up", 3, "12-15", 8.0, 45),
                        ("mountain_climber", 4, "30-45", 8.5, 45),
                    ]),
                ],
            },
            {
                "name": "健身房 · 新手科学全身 3 练 (Full Body)",
                "description": "每周 3 练覆盖全身核心肌群，动作精简高效，最适合零基础入门建立力量底座。",
                "goal": "strength",
                "scene": "gym",
                "level": "beginner",
                "days_per_week": 3,
                "is_active": False,
                "days": [
                    ("Day 1 全身 A", ["quads", "chest", "back", "core"], [
                        ("goblet_squat", 3, "8-12", 7.5, 90),
                        ("dumbbell_incline_press", 3, "8-12", 7.5, 90),
                        ("lat_pulldown", 3, "10-12", 7.5, 90),
                        ("plank", 3, "45", 7.5, 60),
                    ]),
                    ("Day 2 全身 B", ["hamstrings", "shoulders", "back", "biceps"], [
                        ("romanian_deadlift", 3, "8-12", 7.5, 90),
                        ("dumbbell_overhead_press", 3, "8-12", 7.5, 90),
                        ("dumbbell_single_arm_row", 3, "10-12", 7.5, 90),
                        ("dumbbell_bicep_curl", 2, "10-12", 8.0, 60),
                    ]),
                    ("Day 3 全身 C", ["quads", "chest", "glutes", "triceps"], [
                        ("barbell_back_squat", 3, "6-8", 7.5, 120),
                        ("barbell_bench_press", 3, "6-8", 7.5, 120),
                        ("glute_bridge", 3, "12-15", 8.0, 60),
                        ("tricep_rope_pushdown", 2, "12-15", 8.0, 60),
                    ]),
                ],
            },
        ]

        for tpl in templates:
            plan = WorkoutPlan(
                user_id=user.id,
                name=tpl["name"],
                description=tpl["description"],
                goal=tpl["goal"],
                scene=tpl["scene"],
                level=tpl["level"],
                days_per_week=tpl["days_per_week"],
                is_template=True,
                is_active=tpl["is_active"],
            )
            db.add(plan)
            db.flush()
            for day_idx, (day_title, focus, ex_list) in enumerate(tpl["days"], start=1):
                day = PlanDay(plan_id=plan.id, day_order=day_idx, title=day_title, focus_muscles=focus)
                db.add(day)
                db.flush()
                for ex_idx, (code, sets, reps, rpe, rest) in enumerate(ex_list, start=1):
                    ex = ex_map.get(code)
                    if ex:
                        db.add(
                            PlanExercise(
                                plan_day_id=day.id,
                                exercise_id=ex.id,
                                exercise_order=ex_idx,
                                target_sets=sets,
                                target_reps=reps,
                                target_rpe=rpe,
                                rest_seconds=rest,
                            )
                        )
        db.commit()

    # 3. Seed 7 days of sample weight metrics for trend chart demo
    if db.query(BodyMetric).filter(BodyMetric.user_id == user.id).count() == 0:
        today = date.today()
        sample_weights = [73.2, 73.0, 73.1, 72.8, 72.9, 72.6, 72.5]
        for i, w in enumerate(sample_weights):
            d = today - timedelta(days=len(sample_weights) - 1 - i)
            db.add(
                BodyMetric(
                    user_id=user.id,
                    recorded_date=d.isoformat(),
                    weight_kg=w,
                    body_fat_pct=round(18.9 - i * 0.06, 1),
                )
            )
        db.commit()

    # 4. Index RAG Markdown Knowledge Base
    index_knowledge_base_sync(db)
