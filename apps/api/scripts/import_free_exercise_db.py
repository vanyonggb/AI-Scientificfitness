"""Optional CLI utility to bulk-import exercises from GitHub yuhonas/free-exercise-db."""

from __future__ import annotations

import json
import sys
from pathlib import Path
import httpx

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.core.database import SessionLocal, init_db
from app.models.models import Exercise

RAW_JSON_URL = (
    "https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/dist/exercises.json"
)

MUSCLE_MAP = {
    "chest": "chest",
    "lats": "back",
    "middle back": "back",
    "lower back": "back",
    "traps": "back",
    "shoulders": "shoulders",
    "quadriceps": "quads",
    "hamstrings": "hamstrings",
    "glutes": "glutes",
    "biceps": "biceps",
    "triceps": "triceps",
    "abdominals": "core",
    "calves": "calves",
}


def import_from_github(limit: int = 120) -> int:
    init_db()
    resp = httpx.get(RAW_JSON_URL, timeout=30.0)
    resp.raise_for_status()
    items = resp.json()[:limit]

    db = SessionLocal()
    added = 0
    try:
        existing = {code for (code,) in db.query(Exercise.code).all()}
        for item in items:
            code = f"fedb_{item['id']}"
            if code in existing:
                continue
            primary_raw = (item.get("primaryMuscles") or ["chest"])[0].lower()
            primary = MUSCLE_MAP.get(primary_raw, "core")
            secondary = list(
                {MUSCLE_MAP[m.lower()] for m in (item.get("secondaryMuscles") or []) if m.lower() in MUSCLE_MAP}
            )
            equip = (item.get("equipment") or "bodyweight").lower()
            scene = "home" if equip in ("body only", "dumbbell", "bands", "kettlebells") else "gym"
            imgs = [
                f"https://cdn.jsdelivr.net/gh/yuhonas/free-exercise-db@main/exercises/{p}"
                for p in (item.get("images") or [])
            ]
            db.add(
                Exercise(
                    code=code,
                    name=item["name"],
                    name_en=item["name"],
                    primary_muscle=primary,
                    secondary_muscles=secondary,
                    equipment="bodyweight" if equip == "body only" else equip,
                    scene=scene,
                    category="compound" if item.get("mechanic") == "compound" else "isolation",
                    difficulty=item.get("level") or "beginner",
                    cues=(item.get("instructions") or [])[:4],
                    common_mistakes=[],
                    breathing="发力呼气，离心吸气",
                    tempo="3-1-1-0",
                    images=imgs,
                    contraindications=[],
                )
            )
            added += 1
        db.commit()
    finally:
        db.close()
    return added


if __name__ == "__main__":
    n = import_from_github()
    print(f"Imported {n} exercises from yuhonas/free-exercise-db")
