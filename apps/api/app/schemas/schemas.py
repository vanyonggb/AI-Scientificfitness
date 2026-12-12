from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class NutritionTargets(BaseModel):
    bmr: float
    tdee: float
    target_calories: int
    protein_g: int
    carbs_g: int
    fat_g: int
    rationale: str


class SplitRecommendation(BaseModel):
    split_code: str
    split_name: str
    reason: str


class UserProfileUpdate(BaseModel):
    nickname: str | None = None
    avatar_url: str | None = None
    gender: str | None = Field(default=None, pattern="^(male|female)$")
    age: int | None = Field(default=None, ge=14, le=90)
    height_cm: float | None = Field(default=None, ge=120, le=230)
    weight_kg: float | None = Field(default=None, ge=30, le=250)
    body_fat_pct: float | None = Field(default=None, ge=4, le=60)
    activity_level: str | None = None
    goal: str | None = None
    level: str | None = None
    equipment: str | None = None
    days_per_week: int | None = Field(default=None, ge=1, le=7)
    injuries: str | None = None


class UserProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    openid: str
    nickname: str
    avatar_url: str = ""
    gender: str
    age: int
    height_cm: float
    weight_kg: float
    body_fat_pct: float | None
    activity_level: str
    goal: str
    level: str
    equipment: str
    days_per_week: int
    injuries: str
    nutrition: NutritionTargets | None = None
    recommended_split: SplitRecommendation | None = None


class ExerciseCreate(BaseModel):
    name: str
    name_en: str = ""
    primary_muscle: str
    secondary_muscles: list[str] = []
    equipment: str = "dumbbell"
    scene: str = "both"
    category: str = "compound"
    difficulty: str = "beginner"
    cues: list[str] = []
    common_mistakes: list[str] = []
    breathing: str = "发力呼气，离心吸气"
    contraindications: list[str] = []


class ExerciseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    name_en: str
    primary_muscle: str
    secondary_muscles: list[str]
    equipment: str
    scene: str
    category: str
    difficulty: str
    cues: list[str]
    common_mistakes: list[str]
    breathing: str
    tempo: str = "3-1-1-0"
    images: list[str] = []
    contraindications: list[str]
    is_custom: bool


class PlanExerciseIn(BaseModel):
    exercise_id: int
    exercise_order: int = 1
    target_sets: int = 3
    target_reps: str = "8-12"
    target_rpe: float = 8.0
    rest_seconds: int = 90


class PlanDayIn(BaseModel):
    day_order: int = 1
    title: str
    focus_muscles: list[str] = []
    exercises: list[PlanExerciseIn] = []


class WorkoutPlanCreate(BaseModel):
    name: str
    description: str = ""
    goal: str = "hypertrophy"
    scene: str = "gym"
    level: str = "beginner"
    days_per_week: int = 3
    is_active: bool = True
    days: list[PlanDayIn] = []


class PlanExerciseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    exercise_id: int
    exercise_order: int
    target_sets: int
    target_reps: str
    target_rpe: float
    rest_seconds: int
    exercise: ExerciseOut


class PlanDayOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    day_order: int
    title: str
    focus_muscles: list[str]
    exercises: list[PlanExerciseOut]


class WorkoutPlanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    goal: str
    scene: str
    level: str
    days_per_week: int
    is_template: bool
    is_active: bool
    days: list[PlanDayOut]


class SessionStartIn(BaseModel):
    plan_day_id: int | None = None
    title: str = "自由训练"


class SetLogCreate(BaseModel):
    exercise_id: int
    set_order: int = 1
    set_type: str = "working"
    weight_kg: float = Field(ge=0)
    reps: int = Field(ge=1)
    rpe: float | None = Field(default=None, ge=5.0, le=10.0)


class SetLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: int
    exercise_id: int
    set_order: int
    set_type: str
    weight_kg: float
    reps: int
    rpe: float | None
    estimated_1rm: float
    is_pr: bool
    completed_at: datetime


class WorkoutSessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    plan_day_id: int | None
    title: str
    status: str
    started_at: datetime
    ended_at: datetime | None
    duration_seconds: int
    total_volume: float
    notes: str
    sets: list[SetLogOut] = []


class SessionFinishIn(BaseModel):
    notes: str = ""
    duration_seconds: int | None = None


class BodyMetricCreate(BaseModel):
    recorded_date: str
    weight_kg: float = Field(gt=25, lt=300)
    body_fat_pct: float | None = Field(default=None, ge=3, le=60)
    waist_cm: float | None = None
    notes: str = ""


class BodyMetricOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    recorded_date: str
    weight_kg: float
    body_fat_pct: float | None
    waist_cm: float | None
    notes: str


class CoachChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class CitationOut(BaseModel):
    title: str
    category: str
    source: str
    score: float
    excerpt: str


class CoachChatResponse(BaseModel):
    reply: str
    mode: str  # "llm_rag_agent" | "local_rag_agent"
    citations: list[CitationOut] = []
    tool_calls: list[dict] = []
    plan_draft: dict | None = None
