from fastapi.testclient import TestClient

from app.main import app


def test_health_and_profile_assessment():
    with TestClient(app) as client:
        res = client.get("/health")
        assert res.status_code == 200
        assert res.json()["status"] == "ok"

        prof = client.get("/api/v1/profile").json()
        assert prof["nutrition"]["bmr"] > 1200
        assert prof["nutrition"]["tdee"] > prof["nutrition"]["bmr"]
        assert prof["recommended_split"]["split_name"]

        updated = client.put(
            "/api/v1/profile",
            json={"goal": "fat_loss", "equipment": "home_dumbbell", "days_per_week": 4},
        )
        assert updated.status_code == 200
        assert updated.json()["nutrition"]["target_calories"] < updated.json()["nutrition"]["tdee"]


def test_workout_session_pr_and_analytics():
    with TestClient(app) as client:
        exercises = client.get("/api/v1/exercises").json()
        assert len(exercises) >= 15
        ex_id = exercises[0]["id"]
        detail = client.get(f"/api/v1/exercises/{ex_id}").json()
        assert len(detail["images"]) == 2
        assert detail["images"][0].startswith("https://cdn.jsdelivr.net/gh/yuhonas/free-exercise-db")

        sess = client.post("/api/v1/sessions/start", json={"title": "上肢力量测试"}).json()
        prev = client.get(f"/api/v1/exercises/{ex_id}/last-performance").json()
        weight = max(60.0, round(prev.get("best_1rm", 0) + 10.0, 1))
        set1 = client.post(
            f"/api/v1/sessions/{sess['id']}/sets",
            json={"exercise_id": ex_id, "set_order": 1, "weight_kg": weight, "reps": 10, "rpe": 8.0},
        ).json()
        assert set1["estimated_1rm"] == round(weight * (1 + 10 / 30.0), 2)
        assert set1["is_pr"] is True

        finished = client.post(f"/api/v1/sessions/{sess['id']}/finish", json={"notes": "状态很好"}).json()
        assert finished["status"] == "completed"
        assert finished["total_volume"] >= 600.0

        overview = client.get("/api/v1/analytics/overview?days=7").json()
        assert overview["session_count"] >= 1
        assert len(overview["weight_trend"]) >= 1


def test_rag_agent_coach_chat():
    with TestClient(app) as client:
        kb = client.get("/api/v1/coach/knowledge").json()
        assert kb["total_chunks"] >= 5

        resp = client.post(
            "/api/v1/coach/chat",
            json={"message": "家里只有一对哑铃，帮我安排 4 天减脂塑形计划，并告诉我每天吃多少热量和蛋白质"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["reply"]
        assert len(data["citations"]) >= 1
        assert len(data["tool_calls"]) >= 2
        assert data["plan_draft"] is not None
        assert len(data["plan_draft"]["days"]) == 4
