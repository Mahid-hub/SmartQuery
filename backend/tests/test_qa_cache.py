from types import SimpleNamespace

from backend.src import qa_cache


class FakeQdrant:
    def __init__(self, points=None):
        self.points = points or []
        self.upserts = []

    def query_points(self, **kwargs):
        return SimpleNamespace(points=self.points)

    def upsert(self, **kwargs):
        self.upserts.append(kwargs)


def test_cache_lookup_returns_answer_only_above_threshold(monkeypatch):
    client = FakeQdrant([SimpleNamespace(score=0.95, payload={"answer": "Saved"})])
    monkeypatch.setattr(qa_cache, "get_client", lambda: client)
    monkeypatch.setattr(qa_cache, "_ensure_collection", lambda *args: None)
    monkeypatch.setattr(qa_cache, "embed_text", lambda query: [0.1] * 384)
    monkeypatch.setenv("QA_CACHE_MATCH_THRESHOLD", "0.92")

    assert qa_cache.find_cached_answer("a question") == {"answer": "Saved", "score": 0.95}

    client.points[0].score = 0.8
    assert qa_cache.find_cached_answer("a question") is None


def test_save_answer_upserts_question_and_answer(monkeypatch):
    client = FakeQdrant()
    monkeypatch.setattr(qa_cache, "get_client", lambda: client)
    monkeypatch.setattr(qa_cache, "_ensure_collection", lambda *args: None)
    monkeypatch.setattr(qa_cache, "embed_text", lambda query: [0.1] * 384)

    qa_cache.save_answer("  How are you?  ", "I am well.")

    point = client.upserts[0]["points"][0]
    assert point.payload == {"query": "  How are you?  ", "answer": "I am well."}
    assert point.vector == [0.1] * 384
    assert client.upserts[0]["wait"] is True
