from fastapi.testclient import TestClient

from app.main import app


def test_all_8_ai_suite_modules():
    with TestClient(app) as client:
        # 1. Plan Generator (Prompt Chaining) & Rescheduler
        r1 = client.post(
            "/api/v1/ai/plan-generator",
            json={"equipment": "dumbbell", "goal": "fat_loss", "days_per_week": 4, "injuries": "右膝轻微不适"},
        )
        assert r1.status_code == 200
        d1 = r1.json()
        assert len(d1["chain_steps"]) == 4
        assert "| 训练日 |" in d1["markdown_table"]
        assert len(d1["encouragement"]) >= 80
        assert len(d1["absence_policy"]) == 3

        r1b = client.post("/api/v1/ai/plan-reschedule", json={"missed_days": 3, "remaining_days_this_week": 2})
        assert r1b.status_code == 200
        assert r1b.json()["mode"] == "condense_fullbody"

        # 2. Multi-Source Health Weekly Report
        r2 = client.post(
            "/api/v1/ai/weekly-health-report",
            json={"avg_hr": 75, "max_hr": 160, "avg_sleep_hours": 6.5, "avg_steps": 8000, "strength_sessions": 3},
        )
        assert r2.status_code == 200
        d2 = r2.json()
        assert 0 <= d2["fatigue_index"] <= 100
        assert len(d2["recovery_advice"]) >= 2

        # 3. Real-Time Running Voice Coach (each segment <= 40 chars)
        r3 = client.post(
            "/api/v1/ai/running-coach",
            json={"km": 3, "pace": "6'30\"", "hr": 158, "status": "呼吸急促"},
        )
        assert r3.status_code == 200
        segs = r3.json()["segments"]
        assert len(segs) == 3
        for s in segs:
            assert s["char_count"] <= 40

        # 4. Food Photo Analysis
        r4 = client.post(
            "/api/v1/ai/food-vision",
            json={"meal_description": "一碗米饭、一份宫保鸡丁、一份清炒西兰花", "goal_override": "fat_loss"},
        )
        assert r4.status_code == 200
        d4 = r4.json()
        assert len(d4["items"]) == 3
        assert d4["macros"]["carbs_pct"] + d4["macros"]["protein_pct"] + d4["macros"]["fat_pct"] == 100

        # 5. Visual Form Check
        r5 = client.post(
            "/api/v1/ai/form-check",
            json={"exercise_name": "深蹲", "pose_findings": ["膝盖内扣", "背部略微弯曲", "下蹲深度不够"]},
        )
        assert r5.status_code == 200
        d5 = r5.json()
        assert len(d5["errors"]) == 3
        assert len(d5["recommended_drills"]) == 2
        assert "⚠️ 错误点 1" in d5["formatted_report"]

        # 6. Community Challenges & UGC Copy
        r6a = client.get("/api/v1/ai/community/challenges")
        assert r6a.status_code == 200
        assert len(r6a.json()["challenges"]) == 3
        r6b = client.post("/api/v1/ai/community/ugc-copy", json={"distance_km": 5.0})
        assert r6b.status_code == 200
        assert len(r6b.json()["captions"]) == 5

        # 7. Gear Advisor
        r7 = client.post(
            "/api/v1/ai/commerce/gear-recommend",
            json={"recent_habits": "每周 3 次居家 HIIT，2 次瑜伽", "discomfort": "最近膝盖有点不适"},
        )
        assert r7.status_code == 200
        top_ids = [p["id"] for p in r7.json()["recommended_products"][:2]]
        assert top_ids == ["thick_yoga_mat", "patellar_strap"]

        # 8. Contextual AI Membership Popups
        r8 = client.get("/api/v1/ai/commerce/membership-scenes")
        assert r8.status_code == 200
        assert len(r8.json()["scenes"]) == 3
