from fastapi.testclient import TestClient

from app.main import app

c = TestClient(app)


def test_health():
    assert c.get("/health").json() == {"status": "ok"}
    assert c.get("/api/v1/health").status_code == 200


def test_empty_question_is_422():
    assert c.post("/api/v1/chat/ask", json={"question": "   "}).status_code == 422


def test_internal_endpoints_are_protected():
    assert c.get("/api/v1/internal/dataset/status").status_code == 403


def test_public_eval_results_shape():
    assert "available" in c.get("/api/v1/evaluation/results").json()
