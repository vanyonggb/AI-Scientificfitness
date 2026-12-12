"""REST API v1 router for Scientific Fitness Mini-Program."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.science import (
    calculate_moving_average,
    calculate_nutrition_targets,
    calculate_set_volume,
    estimate_1rm,
    evaluate_muscle_volume_status,
    MUSCLE_VOLUME_LANDMARKS,
    recommend_split,
)
from app.models.models import (
    BodyMetric,
    CoachMessage,
    Exercise,
    KnowledgeChunk,
    PlanDay,
    PlanExercise,
    SetLog,
    UserProfile,
    WorkoutPlan,
    WorkoutSession,
)
from app.schemas.schemas import (
    BodyMetricCreate,
    BodyMetricOut,
    CoachChatRequest,
    CoachChatResponse,
    ExerciseCreate,
    ExerciseOut,
    NutritionTargets,
    SessionFinishIn,
    SessionStartIn,
    SetLogCreate,
    SetLogOut,
    SplitRecommendation,
    UserProfileOut,
    UserProfileUpdate,
    WorkoutPlanCreate,
    WorkoutPlanOut,
    WorkoutSessionOut,
)
from app.services.coach_agent import chat_with_coach
from app.services.rag_service import index_knowledge_base_sync
from app.services.seed_service import get_or_create_demo_user

router = APIRouter(prefix="/api/v1")


def _build_profile_out(user: UserProfile) -> UserProfileOut:
    nutrition = calculate_nutrition_targets(
        user.gender, user.weight_kg, user.height_cm, user.age, user.activity_level, user.goal
    )
    split = recommend_split(user.days_per_week, user.equipment, user.level, user.goal)
    out = UserProfileOut.model_validate(user)
    out.nutrition = NutritionTargets(**nutrition)
    out.recommended_split = SplitRecommendation(**split)
    return out


# ---------------- Profile & Scientific Assessment ---------------- #
@router.get("/profile", response_model=UserProfileOut, tags=["Profile"])
def get_profile(db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    return _build_profile_out(user)


@router.put("/profile", response_model=UserProfileOut, tags=["Profile"])
def update_profile(payload: UserProfileUpdate, db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    for k, v in payload.model_dump(exclude_none=True).items():
        setattr(user, k, v)
    db.commit()
    db.refresh(user)
    return _build_profile_out(user)


# ---------------- Exercise Library ---------------- #
@router.get("/exercises", response_model=list[ExerciseOut], tags=["Exercises"])
def list_exercises(
    muscle: str | None = Query(default=None),
    equipment: str | None = Query(default=None),
    scene: str | None = Query(default=None),
    keyword: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    q = db.query(Exercise)
    if muscle:
        q = q.filter(Exercise.primary_muscle == muscle)
    if equipment:
        q = q.filter(Exercise.equipment == equipment)
    if scene in ("gym", "home"):
        q = q.filter(Exercise.scene.in_([scene, "both"]))
    if keyword:
        like = f"%{keyword.strip()}%"
        q = q.filter((Exercise.name.ilike(like)) | (Exercise.name_en.ilike(like)))
    return q.order_by(Exercise.primary_muscle, Exercise.id).all()


@router.get("/exercises/{exercise_id}", response_model=ExerciseOut, tags=["Exercises"])
def get_exercise_detail(exercise_id: int, db: Session = Depends(get_db)):
    ex = db.query(Exercise).filter(Exercise.id == exercise_id).first()
    if not ex:
        raise HTTPException(status_code=404, detail="Exercise not found")
    return ex


@router.post("/exercises", response_model=ExerciseOut, tags=["Exercises"])
def create_exercise(payload: ExerciseCreate, db: Session = Depends(get_db)):
    code = f"custom_{int(datetime.now(timezone.utc).timestamp() * 1000)}"
    ex = Exercise(code=code, is_custom=True, **payload.model_dump())
    db.add(ex)
    db.commit()
    db.refresh(ex)
    return ex


# ---------------- Workout Plans ---------------- #
@router.get("/plans", response_model=list[WorkoutPlanOut], tags=["Plans"])
def list_plans(scene: str | None = Query(default=None), db: Session = Depends(get_db)):
    q = db.query(WorkoutPlan).options(
        joinedload(WorkoutPlan.days).joinedload(PlanDay.exercises).joinedload(PlanExercise.exercise)
    )
    if scene in ("gym", "home"):
        q = q.filter(WorkoutPlan.scene == scene)
    return q.order_by(WorkoutPlan.is_active.desc(), WorkoutPlan.id.desc()).all()


@router.post("/plans", response_model=WorkoutPlanOut, tags=["Plans"])
def create_plan(payload: WorkoutPlanCreate, db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    if payload.is_active:
        db.query(WorkoutPlan).filter(WorkoutPlan.user_id == user.id).update({"is_active": False})

    plan = WorkoutPlan(
        user_id=user.id,
        name=payload.name,
        description=payload.description,
        goal=payload.goal,
        scene=payload.scene,
        level=payload.level,
        days_per_week=payload.days_per_week,
        is_template=False,
        is_active=payload.is_active,
    )
    db.add(plan)
    db.flush()

    for day_in in payload.days:
        day = PlanDay(
            plan_id=plan.id,
            day_order=day_in.day_order,
            title=day_in.title,
            focus_muscles=day_in.focus_muscles,
        )
        db.add(day)
        db.flush()
        for ex_in in day_in.exercises:
            db.add(
                PlanExercise(
                    plan_day_id=day.id,
                    exercise_id=ex_in.exercise_id,
                    exercise_order=ex_in.exercise_order,
                    target_sets=ex_in.target_sets,
                    target_reps=ex_in.target_reps,
                    target_rpe=ex_in.target_rpe,
                    rest_seconds=ex_in.rest_seconds,
                )
            )
    db.commit()
    return (
        db.query(WorkoutPlan)
        .options(joinedload(WorkoutPlan.days).joinedload(PlanDay.exercises).joinedload(PlanExercise.exercise))
        .filter(WorkoutPlan.id == plan.id)
        .first()
    )


@router.post("/plans/{plan_id}/activate", response_model=WorkoutPlanOut, tags=["Plans"])
def activate_plan(plan_id: int, db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    plan = db.query(WorkoutPlan).filter(WorkoutPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    db.query(WorkoutPlan).filter(WorkoutPlan.user_id == user.id).update({"is_active": False})
    plan.is_active = True
    db.commit()
    return (
        db.query(WorkoutPlan)
        .options(joinedload(WorkoutPlan.days).joinedload(PlanDay.exercises).joinedload(PlanExercise.exercise))
        .filter(WorkoutPlan.id == plan_id)
        .first()
    )


# ---------------- Workout Sessions & Progressive Overload ---------------- #
@router.post("/sessions/start", response_model=WorkoutSessionOut, tags=["Sessions"])
def start_session(payload: SessionStartIn, db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    title = payload.title
    if payload.plan_day_id:
        day = db.query(PlanDay).filter(PlanDay.id == payload.plan_day_id).first()
        if day:
            title = day.title
    sess = WorkoutSession(user_id=user.id, plan_day_id=payload.plan_day_id, title=title, status="in_progress")
    db.add(sess)
    db.commit()
    db.refresh(sess)
    return sess


@router.post("/sessions/{session_id}/sets", response_model=SetLogOut, tags=["Sessions"])
def log_set(session_id: int, payload: SetLogCreate, db: Session = Depends(get_db)):
    sess = db.query(WorkoutSession).filter(WorkoutSession.id == session_id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")

    est_1rm = estimate_1rm(payload.weight_kg, payload.reps)
    prev_best = (
        db.query(SetLog)
        .filter(
            SetLog.exercise_id == payload.exercise_id,
            SetLog.set_type != "warmup",
        )
        .order_by(SetLog.estimated_1rm.desc())
        .first()
    )
    is_pr = payload.set_type != "warmup" and est_1rm > 0 and (prev_best is None or est_1rm > prev_best.estimated_1rm)

    entry = SetLog(
        session_id=session_id,
        exercise_id=payload.exercise_id,
        set_order=payload.set_order,
        set_type=payload.set_type,
        weight_kg=payload.weight_kg,
        reps=payload.reps,
        rpe=payload.rpe,
        estimated_1rm=est_1rm,
        is_pr=is_pr,
    )
    db.add(entry)
    if payload.set_type != "warmup":
        sess.total_volume = round((sess.total_volume or 0.0) + calculate_set_volume(payload.weight_kg, payload.reps), 2)
    db.commit()
    db.refresh(entry)
    return entry


@router.post("/sessions/{session_id}/finish", response_model=WorkoutSessionOut, tags=["Sessions"])
def finish_session(session_id: int, payload: SessionFinishIn, db: Session = Depends(get_db)):
    sess = (
        db.query(WorkoutSession)
        .options(joinedload(WorkoutSession.sets))
        .filter(WorkoutSession.id == session_id)
        .first()
    )
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")
    now = datetime.now(timezone.utc)
    sess.status = "completed"
    sess.ended_at = now
    sess.notes = payload.notes
    if payload.duration_seconds is not None:
        sess.duration_seconds = payload.duration_seconds
    else:
        started = sess.started_at
        if started.tzinfo is None:
            started = started.replace(tzinfo=timezone.utc)
        sess.duration_seconds = max(int((now - started).total_seconds()), 60)
    db.commit()
    db.refresh(sess)
    return sess


@router.get("/sessions/history", response_model=list[WorkoutSessionOut], tags=["Sessions"])
def session_history(limit: int = Query(default=15, le=50), db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    return (
        db.query(WorkoutSession)
        .options(joinedload(WorkoutSession.sets))
        .filter(WorkoutSession.user_id == user.id)
        .order_by(WorkoutSession.started_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/exercises/{exercise_id}/last-performance", tags=["Sessions"])
def get_last_performance(exercise_id: int, db: Session = Depends(get_db)):
    """Return the most recent working sets for progressive overload reference."""
    last_set = (
        db.query(SetLog)
        .filter(SetLog.exercise_id == exercise_id, SetLog.set_type != "warmup")
        .order_by(SetLog.completed_at.desc())
        .first()
    )
    if not last_set:
        return {"has_history": False, "sets": [], "best_1rm": 0}

    sets = (
        db.query(SetLog)
        .filter(SetLog.session_id == last_set.session_id, SetLog.exercise_id == exercise_id)
        .order_by(SetLog.set_order.asc())
        .all()
    )
    best = (
        db.query(SetLog)
        .filter(SetLog.exercise_id == exercise_id)
        .order_by(SetLog.estimated_1rm.desc())
        .first()
    )
    return {
        "has_history": True,
        "best_1rm": best.estimated_1rm if best else 0,
        "sets": [
            {"set_order": s.set_order, "weight_kg": s.weight_kg, "reps": s.reps, "rpe": s.rpe}
            for s in sets
        ],
    }


# ---------------- Analytics & Body Metrics ---------------- #
@router.get("/analytics/overview", tags=["Analytics"])
def analytics_overview(days: int = Query(default=7, ge=1, le=90), db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    since = datetime.now(timezone.utc) - timedelta(days=days)
    sessions = (
        db.query(WorkoutSession)
        .options(joinedload(WorkoutSession.sets).joinedload(SetLog.exercise))
        .filter(WorkoutSession.user_id == user.id, WorkoutSession.started_at >= since)
        .all()
    )

    muscle_sets: dict[str, float] = {m: 0.0 for m in MUSCLE_VOLUME_LANDMARKS}
    total_volume = 0.0
    pr_count = 0

    for sess in sessions:
        total_volume += sess.total_volume or 0.0
        for s in sess.sets:
            if s.set_type == "warmup":
                continue
            if s.is_pr:
                pr_count += 1
            if s.exercise:
                pm = s.exercise.primary_muscle
                muscle_sets[pm] = muscle_sets.get(pm, 0.0) + 1.0
                for sm in s.exercise.secondary_muscles or []:
                    muscle_sets[sm] = muscle_sets.get(sm, 0.0) + 0.5

    muscle_volume = []
    for muscle, sets_count in muscle_sets.items():
        mev, mav, mrv = MUSCLE_VOLUME_LANDMARKS.get(muscle, (8, 16, 22))
        muscle_volume.append(
            {
                "muscle": muscle,
                "effective_sets": round(sets_count, 1),
                "mev": mev,
                "mav": mav,
                "mrv": mrv,
                "status": evaluate_muscle_volume_status(muscle, sets_count),
            }
        )

    metrics = (
        db.query(BodyMetric)
        .filter(BodyMetric.user_id == user.id)
        .order_by(BodyMetric.recorded_date.asc())
        .limit(30)
        .all()
    )
    weights = [m.weight_kg for m in metrics]
    ma7 = calculate_moving_average(weights, window=7)
    weight_trend = [
        {
            "date": m.recorded_date,
            "weight_kg": m.weight_kg,
            "ma7_kg": ma7[i],
            "body_fat_pct": m.body_fat_pct,
        }
        for i, m in enumerate(metrics)
    ]

    return {
        "days": days,
        "session_count": len(sessions),
        "total_volume_kg": round(total_volume, 1),
        "pr_count": pr_count,
        "muscle_volume": muscle_volume,
        "weight_trend": weight_trend,
    }


@router.get("/metrics", response_model=list[BodyMetricOut], tags=["Analytics"])
def list_metrics(db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    return (
        db.query(BodyMetric)
        .filter(BodyMetric.user_id == user.id)
        .order_by(BodyMetric.recorded_date.desc())
        .limit(60)
        .all()
    )


@router.post("/metrics", response_model=BodyMetricOut, tags=["Analytics"])
def add_metric(payload: BodyMetricCreate, db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    existing = (
        db.query(BodyMetric)
        .filter(BodyMetric.user_id == user.id, BodyMetric.recorded_date == payload.recorded_date)
        .first()
    )
    if existing:
        existing.weight_kg = payload.weight_kg
        existing.body_fat_pct = payload.body_fat_pct
        existing.waist_cm = payload.waist_cm
        existing.notes = payload.notes
        metric = existing
    else:
        metric = BodyMetric(user_id=user.id, **payload.model_dump())
        db.add(metric)
    user.weight_kg = payload.weight_kg
    if payload.body_fat_pct is not None:
        user.body_fat_pct = payload.body_fat_pct
    db.commit()
    db.refresh(metric)
    return metric


# ---------------- RAG + Agent Scientific Coach ---------------- #
@router.post("/coach/chat", response_model=CoachChatResponse, tags=["AI Coach (RAG Agent)"])
async def coach_chat(payload: CoachChatRequest, db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    result = await chat_with_coach(db, user, payload.message)
    return result


@router.get("/coach/history", tags=["AI Coach (RAG Agent)"])
def coach_history(limit: int = Query(default=20, le=50), db: Session = Depends(get_db)):
    user = get_or_create_demo_user(db)
    rows = (
        db.query(CoachMessage)
        .filter(CoachMessage.user_id == user.id)
        .order_by(CoachMessage.id.desc())
        .limit(limit)
        .all()
    )
    rows.reverse()
    return [
        {
            "id": r.id,
            "role": r.role,
            "content": r.content,
            "citations": r.citations,
            "tool_calls": r.tool_calls,
            "plan_draft": r.plan_draft,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.get("/coach/knowledge", tags=["AI Coach (RAG Agent)"])
def list_knowledge_chunks(db: Session = Depends(get_db)):
    chunks = db.query(KnowledgeChunk).order_by(KnowledgeChunk.category, KnowledgeChunk.id).all()
    return {
        "total_chunks": len(chunks),
        "items": [
            {"id": c.id, "title": c.title, "category": c.category, "source": c.source}
            for c in chunks
        ],
    }


@router.post("/coach/knowledge/reindex", tags=["AI Coach (RAG Agent)"])
def reindex_knowledge(db: Session = Depends(get_db)):
    count = index_knowledge_base_sync(db, force=True)
    return {"reindexed_chunks": count}
