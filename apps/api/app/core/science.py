"""Evidence-based exercise science & nutrition calculation engine."""

from __future__ import annotations

ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,       # 久坐少动
    "light": 1.375,         # 每周轻度活动 1-3 天
    "moderate": 1.55,       # 中等活动 3-5 天
    "active": 1.725,        # 高强度活动 6-7 天
    "very_active": 1.9,     # 体力劳动/专业训练
}

# Weekly effective working sets reference (MEV = min effective, MAV = max adaptive, MRV = max recoverable)
MUSCLE_VOLUME_LANDMARKS: dict[str, tuple[int, int, int]] = {
    "chest": (8, 16, 22),
    "back": (10, 18, 24),
    "shoulders": (8, 16, 22),
    "quads": (8, 16, 20),
    "hamstrings": (6, 12, 18),
    "glutes": (6, 14, 20),
    "biceps": (6, 14, 20),
    "triceps": (6, 12, 18),
    "core": (6, 12, 18),
    "calves": (6, 12, 16),
}


def calculate_bmr(gender: str, weight_kg: float, height_cm: float, age: int) -> float:
    """Mifflin-St Jeor equation for Basal Metabolic Rate (kcal/day)."""
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    if gender == "male":
        return round(base + 5, 1)
    return round(base - 161, 1)


def calculate_tdee(bmr: float, activity_level: str) -> float:
    multiplier = ACTIVITY_MULTIPLIERS.get(activity_level, 1.55)
    return round(bmr * multiplier, 1)


def calculate_nutrition_targets(
    gender: str,
    weight_kg: float,
    height_cm: float,
    age: int,
    activity_level: str,
    goal: str,
) -> dict:
    """Compute evidence-based daily calories and macronutrient targets."""
    bmr = calculate_bmr(gender, weight_kg, height_cm, age)
    tdee = calculate_tdee(bmr, activity_level)

    if goal == "hypertrophy":
        target_calories = round(tdee + 250)
        protein_per_kg = 1.9
        fat_ratio = 0.25
        rationale = "温和热量盈余 (+250 kcal) 兼顾肌肉合成与控脂，蛋白质约 1.9g/kg。"
    elif goal == "fat_loss":
        target_calories = max(round(tdee - 450), round(bmr * 1.05))
        protein_per_kg = 2.1
        fat_ratio = 0.25
        rationale = "科学热量缺口 (-450 kcal 且不低于安全代谢底线)，高蛋白 (2.1g/kg) 最大化保留瘦体重。"
    elif goal == "strength":
        target_calories = round(tdee + 150)
        protein_per_kg = 1.8
        fat_ratio = 0.27
        rationale = "轻微热量盈余 (+150 kcal) 支撑高强度神经肌肉恢复与糖原储备。"
    else:  # recomp / maintain
        target_calories = round(tdee)
        protein_per_kg = 2.0
        fat_ratio = 0.25
        rationale = "维持热量平衡 + 高蛋白摄入 (2.0g/kg)，适合新手体成分重组（增肌减脂同步）。"

    protein_g = round(weight_kg * protein_per_kg)
    fat_g = max(round((target_calories * fat_ratio) / 9), round(weight_kg * 0.7))
    remaining_kcal = max(target_calories - protein_g * 4 - fat_g * 9, 80 * 4)
    carbs_g = round(remaining_kcal / 4)

    return {
        "bmr": bmr,
        "tdee": tdee,
        "target_calories": target_calories,
        "protein_g": protein_g,
        "carbs_g": carbs_g,
        "fat_g": fat_g,
        "rationale": rationale,
    }


def estimate_1rm(weight_kg: float, reps: int) -> float:
    """Epley 1RM estimation formula; exact weight when reps <= 1."""
    if weight_kg <= 0 or reps <= 0:
        return 0.0
    if reps == 1:
        return round(weight_kg, 2)
    return round(weight_kg * (1 + reps / 30.0), 2)


def calculate_set_volume(weight_kg: float, reps: int) -> float:
    return round(max(weight_kg, 0.0) * max(reps, 0), 2)


def evaluate_muscle_volume_status(muscle: str, weekly_sets: float) -> str:
    mev, mav, mrv = MUSCLE_VOLUME_LANDMARKS.get(muscle, (8, 16, 22))
    if weekly_sets < mev:
        return "low"
    if weekly_sets <= mav:
        return "optimal"
    if weekly_sets <= mrv:
        return "high"
    return "overreaching"


def recommend_split(days_per_week: int, equipment: str, level: str, goal: str) -> dict:
    """Recommend an evidence-based training split for both gym & home users."""
    if equipment in ("home_dumbbell", "bodyweight"):
        return {
            "split_code": "home_sculpt_4d" if days_per_week >= 4 else "home_fullbody_3d",
            "split_name": "居家哑铃/徒手全身循环塑形" if days_per_week <= 3 else "居家上下肢减脂塑形 4 练",
            "reason": "针对居家有限器械，优先安排多关节复合动作与代谢阻力循环，兼顾减脂效率与肌力保持。",
        }

    if days_per_week <= 3 or level == "beginner":
        return {
            "split_code": "gym_fullbody_3d",
            "split_name": "科学全身分化 (Full Body 3 练)",
            "reason": "每周 3 次全身刺激，单肌群频率高、动作模式学习快，最符合新手与时间紧张人群的循证增肌/力量效率。",
        }
    if days_per_week == 4:
        return {
            "split_code": "gym_upper_lower_4d",
            "split_name": "经典上下肢分化 (Upper / Lower 4 练)",
            "reason": "每个肌群每周训练 2 次，在单次容量与恢复周期（48-72h）之间达到黄金平衡。",
        }
    return {
        "split_code": "gym_ppl_6d",
        "split_name": "推拉腿高频分化 (PPL 5-6 练)",
        "reason": "适合中高阶训练者，精准分配高周有效组数（14-20 组/肌群），避免单次训练疲劳过度堆积。",
    }


def calculate_moving_average(values: list[float], window: int = 7) -> list[float]:
    result: list[float] = []
    for i in range(len(values)):
        start = max(0, i - window + 1)
        chunk = values[start : i + 1]
        result.append(round(sum(chunk) / len(chunk), 2))
    return result
