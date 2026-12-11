"""REST API router for all 8 AI Fitness Suite modules."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.ai_core_service import (
    analyze_food_photo,
    generate_plan_chain,
    generate_running_voice_cue,
    generate_weekly_health_report,
    reschedule_missed_workout,
)
from app.services.ai_growth_service import (
    MEMBERSHIP_SCENES,
    RUNNING_CHALLENGES,
    analyze_exercise_form,
    generate_ugc_captions,
    get_membership_popup,
    recommend_fitness_gear,
)
from app.services.seed_service import get_or_create_demo_user

router = APIRouter(prefix="/api/v1/ai", tags=["AI Fitness Suite (8 Modules)"])


class PlanGeneratorIn(BaseModel):
    height_cm: float = 176.0
    weight_kg: float = 74.0
    body_fat_pct: float | None = 20.0
    level: str = "beginner"
    goal: str = "fat_loss"
    days_per_week: int = Field(default=4, ge=2, le=6)
    equipment: str = "dumbbell"  # bodyweight | dumbbell | gym
    injuries: str = "右膝轻微不适"


class PlanRescheduleIn(BaseModel):
    missed_days: int = Field(default=2, ge=1, le=30)
    remaining_days_this_week: int = Field(default=2, ge=0, le=6)


class WeeklyHealthReportIn(BaseModel):
    avg_hr: int = 75
    max_hr: int = 160
    avg_sleep_hours: float = 6.5
    avg_steps: int = 8000
    strength_sessions: int | None = None


class RunningCoachIn(BaseModel):
    km: int = Field(default=3, ge=1, le=100)
    pace: str = "6'30\""
    hr: int = Field(default=158, ge=60, le=220)
    status: str = "呼吸急促"


class FoodVisionIn(BaseModel):
    meal_description: str = "一碗米饭、一份宫保鸡丁、一份清炒西兰花"
    image_base64: str | None = None
    goal_override: str | None = "fat_loss"


class FormCheckIn(BaseModel):
    exercise_name: str = "深蹲"
    pose_findings: list[str] = ["膝盖内扣", "背部略微弯曲", "下蹲深度不够"]


class UgcCopyIn(BaseModel):
    distance_km: float = 5.0
    pace: str = "6'15\""
    avg_hr: int = 146


class GearRecommendIn(BaseModel):
    recent_habits: str = "每周 3 次居家 HIIT，2 次瑜伽"
    discomfort: str = "最近膝盖有点不适"


# 1. 智能训练计划生成器（Prompt Chaining + 缺席重排）
@router.post("/plan-generator")
async def api_plan_generator(payload: PlanGeneratorIn):
    return await generate_plan_chain(payload.model_dump())


@router.post("/plan-reschedule")
def api_plan_reschedule(payload: PlanRescheduleIn):
    return reschedule_missed_workout(payload.missed_days, payload.remaining_days_this_week)


# 2. 多源健康数据聚合分析（《用户身体状态周报》）
@router.post("/weekly-health-report")
async def api_weekly_health_report(payload: WeeklyHealthReportIn, db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    return await generate_weekly_health_report(
        db,
        user,
        avg_hr=payload.avg_hr,
        max_hr=payload.max_hr,
        avg_sleep_hours=payload.avg_sleep_hours,
        avg_steps=payload.avg_steps,
        strength_sessions=payload.strength_sessions,
    )


# 3. AI 实时语音陪跑教练
@router.post("/running-coach")
async def api_running_coach(payload: RunningCoachIn):
    return await generate_running_voice_cue(payload.km, payload.pace, payload.hr, payload.status)


# 4. AI 饮食拍照分析
@router.post("/food-vision")
async def api_food_vision(payload: FoodVisionIn, db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    return await analyze_food_photo(
        user,
        meal_description=payload.meal_description,
        image_base64=payload.image_base64,
        goal_override=payload.goal_override,
    )


# 5. AI 视觉动作纠错
@router.post("/form-check")
def api_form_check(payload: FormCheckIn):
    return analyze_exercise_form(payload.exercise_name, payload.pose_findings)


# 6. 社区赛事与 UGC 打卡文案
@router.get("/community/challenges")
def api_community_challenges():
    return {"challenges": RUNNING_CHALLENGES}


@router.post("/community/ugc-copy")
def api_community_ugc_copy(payload: UgcCopyIn):
    return {"captions": generate_ugc_captions(payload.distance_km, payload.pace, payload.avg_hr)}


# 7. 智能装备导购
@router.post("/commerce/gear-recommend")
def api_gear_recommend(payload: GearRecommendIn):
    return recommend_fitness_gear(payload.recent_habits, payload.discomfort)


# 8. AI 会员订阅场景化转化弹窗
@router.get("/commerce/membership-popup")
def api_membership_popup(scene: str = Query(default="missed_3_days")):
    return get_membership_popup(scene)


@router.get("/commerce/membership-scenes")
def api_membership_scenes():
    return {"scenes": list(MEMBERSHIP_SCENES.values())}
