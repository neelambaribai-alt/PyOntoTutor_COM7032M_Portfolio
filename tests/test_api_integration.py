"""End-to-end integration tests for FastAPI + OWL Ontology ITS workflows and security headers."""

import asyncio

import httpx

from app.main import app


async def _req(method: str, url: str, **kwargs):
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        return await client.request(method, url, **kwargs)


def test_health_and_security_headers():
    resp = asyncio.run(_req("GET", "/api/health"))
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"
    assert data["ontology_loaded"] is True
    assert data["topics_count"] == 6
    assert data["items_count"] == 18

    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert resp.headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in resp.headers["Content-Security-Policy"]


def test_progressive_misconception_diagnosis_and_mastery_unlock():
    learner = "pytest-learner-1"
    reset_resp = asyncio.run(_req("POST", f"/api/reset/{learner}"))
    assert reset_resp.status_code == 200

    # 1. Submit incorrect answer on Item_Cond_1 (option B triggers Misconception_ElifFallthrough)
    wrong_1 = asyncio.run(
        _req(
            "POST",
            "/api/submit",
            json={"learner_id": learner, "item_id": "Item_Cond_1", "selected_option": "B"},
        )
    )
    assert wrong_1.status_code == 200
    w1 = wrong_1.json()
    assert w1["correct"] is False
    assert w1["misconception"]["id"] == "Misconception_ElifFallthrough"
    assert w1["misconception"]["current_tier"] == 1
    assert len(w1["misconception"]["all_hints"]) == 1
    assert len(w1["reasoning_trace"]) >= 4

    # 2. Request progressive hint escalation -> Tier 2 on the SAME diagnosed misconception
    hint_2 = asyncio.run(
        _req("POST", "/api/hint", json={"learner_id": learner, "item_id": "Item_Cond_1"})
    )
    assert hint_2.status_code == 200
    assert hint_2.json()["hint_tier"] == 2
    assert hint_2.json()["diagnosis"]["id"] == "Misconception_ElifFallthrough"
    assert len(hint_2.json()["diagnosis"]["all_hints"]) == 2

    # 3. Solve all 3 items in Topic_ConditionalBasics to unlock dependent topics
    for item_id, ans in [("Item_Cond_1", "A"), ("Item_Cond_2", "B"), ("Item_Cond_3", "C")]:
        ok = asyncio.run(
            _req(
                "POST",
                "/api/submit",
                json={"learner_id": learner, "item_id": item_id, "selected_option": ans},
            )
        )
        assert ok.status_code == 200
        assert ok.json()["correct"] is True

    dash = asyncio.run(_req("GET", f"/api/dashboard/{learner}")).json()
    topic_map = {t["topic_id"]: t for t in dash["topic_progress"]}
    assert topic_map["Topic_ConditionalBasics"]["mastered"] is True
    assert topic_map["Topic_NestedConditionals"]["unlocked"] is True
    assert topic_map["Topic_ForLoops"]["unlocked"] is True


def test_input_validation_rejects_malformed_submission():
    bad = asyncio.run(
        _req(
            "POST",
            "/api/submit",
            json={"learner_id": "bad id!", "item_id": "Item_Cond_1", "selected_option": "Z"},
        )
    )
    assert bad.status_code == 422


def test_frontend_index_served():
    resp = asyncio.run(_req("GET", "/"))
    assert resp.status_code == 200
    assert "PyOntoTutor" in resp.text
