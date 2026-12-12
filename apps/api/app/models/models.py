from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    openid: Mapped[str] = mapped_column(String(64), unique=True, index=True, default="demo-user")
    nickname: Mapped[str] = mapped_column(String(64), default="科学健身者")
    avatar_url: Mapped[str] = mapped_column(String(512), default="")
    gender: Mapped[str] = mapped_column(String(16), default="male")  # male | female
    age: Mapped[int] = mapped_column(Integer, default=26)
    height_cm: Mapped[float] = mapped_column(Float, default=175.0)
    weight_kg: Mapped[float] = mapped_column(Float, default=70.0)
    body_fat_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    activity_level: Mapped[str] = mapped_column(String(24), default="moderate")
    goal: Mapped[str] = mapped_column(String(24), default="hypertrophy")  # hypertrophy | fat_loss | strength | maintain
    level: Mapped[str] = mapped_column(String(24), default="beginner")  # beginner | intermediate | advanced
    equipment: Mapped[str] = mapped_column(String(32), default="commercial_gym")  # commercial_gym | home_dumbbell | bodyweight
    days_per_week: Mapped[int] = mapped_column(Integer, default=4)
    injuries: Mapped[str] = mapped_column(String(256), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Exercise(Base):
    __tablename__ = "exercises"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(128), index=True)
    name_en: Mapped[str] = mapped_column(String(128), default="")
    primary_muscle: Mapped[str] = mapped_column(String(32), index=True)
    secondary_muscles: Mapped[list[str]] = mapped_column(JSON, default=list)
    equipment: Mapped[str] = mapped_column(String(32), index=True)  # barbell | dumbbell | machine | cable | bodyweight
    scene: Mapped[str] = mapped_column(String(24), default="both")  # gym | home | both
    category: Mapped[str] = mapped_column(String(24), default="compound")  # compound | isolation | cardio
    difficulty: Mapped[str] = mapped_column(String(24), default="beginner")
    cues: Mapped[list[str]] = mapped_column(JSON, default=list)
    common_mistakes: Mapped[list[str]] = mapped_column(JSON, default=list)
    breathing: Mapped[str] = mapped_column(String(128), default="发力呼气，离心吸气")
    tempo: Mapped[str] = mapped_column(String(32), default="3-1-1-0")  # Eccentric-Pause-Concentric-Top
    images: Mapped[list[str]] = mapped_column(JSON, default=list)
    contraindications: Mapped[list[str]] = mapped_column(JSON, default=list)  # e.g. ["shoulder", "lower_back"]
    is_custom: Mapped[bool] = mapped_column(Boolean, default=False)


class WorkoutPlan(Base):
    __tablename__ = "workout_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("user_profiles.id"), nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(128))
    description: Mapped[str] = mapped_column(Text, default="")
    goal: Mapped[str] = mapped_column(String(24), default="hypertrophy")
    scene: Mapped[str] = mapped_column(String(24), default="gym")  # gym | home
    level: Mapped[str] = mapped_column(String(24), default="beginner")
    days_per_week: Mapped[int] = mapped_column(Integer, default=3)
    is_template: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    days: Mapped[list[PlanDay]] = relationship(
        "PlanDay",
        back_populates="plan",
        cascade="all, delete-orphan",
        order_by="PlanDay.day_order",
    )


class PlanDay(Base):
    __tablename__ = "plan_days"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    plan_id: Mapped[int] = mapped_column(ForeignKey("workout_plans.id"), index=True)
    day_order: Mapped[int] = mapped_column(Integer, default=1)
    title: Mapped[str] = mapped_column(String(64))
    focus_muscles: Mapped[list[str]] = mapped_column(JSON, default=list)

    plan: Mapped[WorkoutPlan] = relationship("WorkoutPlan", back_populates="days")
    exercises: Mapped[list[PlanExercise]] = relationship(
        "PlanExercise",
        back_populates="plan_day",
        cascade="all, delete-orphan",
        order_by="PlanExercise.exercise_order",
    )


class PlanExercise(Base):
    __tablename__ = "plan_exercises"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    plan_day_id: Mapped[int] = mapped_column(ForeignKey("plan_days.id"), index=True)
    exercise_id: Mapped[int] = mapped_column(ForeignKey("exercises.id"), index=True)
    exercise_order: Mapped[int] = mapped_column(Integer, default=1)
    target_sets: Mapped[int] = mapped_column(Integer, default=3)
    target_reps: Mapped[str] = mapped_column(String(24), default="8-12")
    target_rpe: Mapped[float] = mapped_column(Float, default=8.0)
    rest_seconds: Mapped[int] = mapped_column(Integer, default=90)

    plan_day: Mapped[PlanDay] = relationship("PlanDay", back_populates="exercises")
    exercise: Mapped[Exercise] = relationship("Exercise")


class WorkoutSession(Base):
    __tablename__ = "workout_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_profiles.id"), index=True)
    plan_day_id: Mapped[int | None] = mapped_column(ForeignKey("plan_days.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(128), default="自由训练")
    status: Mapped[str] = mapped_column(String(24), default="in_progress")  # in_progress | completed
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_seconds: Mapped[int] = mapped_column(Integer, default=0)
    total_volume: Mapped[float] = mapped_column(Float, default=0.0)
    notes: Mapped[str] = mapped_column(Text, default="")

    sets: Mapped[list[SetLog]] = relationship(
        "SetLog",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="SetLog.id",
    )


class SetLog(Base):
    __tablename__ = "set_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("workout_sessions.id"), index=True)
    exercise_id: Mapped[int] = mapped_column(ForeignKey("exercises.id"), index=True)
    set_order: Mapped[int] = mapped_column(Integer, default=1)
    set_type: Mapped[str] = mapped_column(String(16), default="working")  # warmup | working | drop | failure
    weight_kg: Mapped[float] = mapped_column(Float, default=0.0)
    reps: Mapped[int] = mapped_column(Integer, default=0)
    rpe: Mapped[float | None] = mapped_column(Float, nullable=True)
    estimated_1rm: Mapped[float] = mapped_column(Float, default=0.0)
    is_pr: Mapped[bool] = mapped_column(Boolean, default=False)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    session: Mapped[WorkoutSession] = relationship("WorkoutSession", back_populates="sets")
    exercise: Mapped[Exercise] = relationship("Exercise")


class BodyMetric(Base):
    __tablename__ = "body_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_profiles.id"), index=True)
    recorded_date: Mapped[str] = mapped_column(String(16), index=True)  # YYYY-MM-DD
    weight_kg: Mapped[float] = mapped_column(Float)
    body_fat_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    waist_cm: Mapped[float | None] = mapped_column(Float, nullable=True)
    notes: Mapped[str] = mapped_column(String(256), default="")


class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    doc_id: Mapped[str] = mapped_column(String(64), index=True)
    title: Mapped[str] = mapped_column(String(128))
    category: Mapped[str] = mapped_column(String(32), index=True)
    source: Mapped[str] = mapped_column(String(128))
    content: Mapped[str] = mapped_column(Text)
    keywords: Mapped[list[str]] = mapped_column(JSON, default=list)
    # Stored as JSON float array for universal SQLite/PostgreSQL compatibility
    embedding: Mapped[list[float] | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class CoachMessage(Base):
    __tablename__ = "coach_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_profiles.id"), index=True)
    role: Mapped[str] = mapped_column(String(16))  # user | assistant
    content: Mapped[str] = mapped_column(Text)
    citations: Mapped[list[dict]] = mapped_column(JSON, default=list)
    tool_calls: Mapped[list[dict]] = mapped_column(JSON, default=list)
    plan_draft: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class WorkoutPlaylist(Base):
    __tablename__ = "workout_playlists"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_profiles.id"), index=True)
    platform: Mapped[str] = mapped_column(String(32), default="qq_music")  # qq_music | netease | kugou | kuwo | apple | other
    title: Mapped[str] = mapped_column(String(128))
    share_url: Mapped[str] = mapped_column(String(512), default="")
    scene: Mapped[str] = mapped_column(String(32), default="strength")  # strength | running | hiit | yoga
    bpm_tag: Mapped[str] = mapped_column(String(32), default="130-150 BPM")
    notes: Mapped[str] = mapped_column(String(256), default="")
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    tracks: Mapped[list[PlaylistTrack]] = relationship(
        "PlaylistTrack",
        back_populates="playlist",
        cascade="all, delete-orphan",
        order_by="PlaylistTrack.id",
    )


class PlaylistTrack(Base):
    __tablename__ = "playlist_tracks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    playlist_id: Mapped[int] = mapped_column(ForeignKey("workout_playlists.id"), index=True)
    title: Mapped[str] = mapped_column(String(128))
    artist: Mapped[str] = mapped_column(String(64), default="本地导入")
    audio_url: Mapped[str] = mapped_column(String(512))
    duration_seconds: Mapped[int] = mapped_column(Integer, default=16)
    source_type: Mapped[str] = mapped_column(String(24), default="upload")  # upload | direct_url | builtin
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    playlist: Mapped[WorkoutPlaylist] = relationship("WorkoutPlaylist", back_populates="tracks")
