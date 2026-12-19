from fastapi.testclient import TestClient

from backend import api


client = TestClient(api.app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_cache_hit_returns_saved_answer_without_groq_or_document_search(monkeypatch):
    monkeypatch.setattr(
        api, "find_cached_answer", lambda query: {"answer": "Previously saved answer.", "score": 0.98}
    )
    monkeypatch.setattr(api, "generate_model_answer", lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError()))
    monkeypatch.setattr(api, "save_answer", lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError()))

    response = client.post("/api/chat", json={"query": "same question"})

    assert response.status_code == 200
    assert response.json() == {
        "answer": "Previously saved answer.",
        "cache_hit": True,
        "tokens_saved": 3,
    }


def test_cache_miss_generates_answer_and_saves_it(monkeypatch):
    calls = []
    monkeypatch.setattr(api, "find_cached_answer", lambda query: None)
    monkeypatch.setattr(api, "generate_model_answer", lambda query: "Fresh answer.")
    monkeypatch.setattr(api, "save_answer", lambda query, answer: calls.append((query, answer)))

    response = client.post("/api/chat", json={"query": "  new question  "})

    assert response.status_code == 200
    assert response.json() == {"answer": "Fresh answer.", "cache_hit": False, "tokens_saved": 0}
    assert calls == [("new question", "Fresh answer.")]


def test_blank_query_is_rejected(monkeypatch):
    response = client.post("/api/chat", json={"query": "   "})

    assert response.status_code == 422


def test_upstream_failure_returns_gateway_error(monkeypatch):
    monkeypatch.setattr(api, "find_cached_answer", lambda query: None)
    monkeypatch.setattr(api, "generate_model_answer", lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError("offline")))

    response = client.post("/api/chat", json={"query": "new question"})

    assert response.status_code == 502
    assert "Unable to answer query" in response.json()["detail"]
