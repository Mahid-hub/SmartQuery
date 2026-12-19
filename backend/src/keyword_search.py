import os
from pathlib import Path
from dotenv import load_dotenv
from .ingest import load_documents
from .chunker import recursive_chunk_text
from rank_bm25 import BM25Okapi

load_dotenv()

_all_chunks = None
_bm25 = None


def _get_index():
    global _all_chunks, _bm25
    if _all_chunks is not None:
        return _all_chunks, _bm25

    size = int(os.getenv("chunk-size") or os.getenv("CHUNK_SIZE", "1000"))
    raw_path = Path(__file__).resolve().parent.parent / "data" / "raw"
    documents = load_documents(raw_path)
    _all_chunks = []
    for doc in documents:
        for chunk in recursive_chunk_text(doc["text"], size, doc):
            chunk["chunk_id"] = str(len(_all_chunks) + 1)
            _all_chunks.append(chunk)

    tokenized_chunks = [chunk["text"].lower().split() for chunk in _all_chunks]
    _bm25 = BM25Okapi(tokenized_chunks) if tokenized_chunks else None
    return _all_chunks, _bm25

def keyword_search(query, limit):
    all_chunks, bm25 = _get_index()
    if bm25 is None:
        return []

    query_tokens = query.lower().split()
    scores = bm25.get_scores(query_tokens)

    ranked_indexes = sorted(
        range(len(scores)),
        key=lambda i:scores[i],
        reverse=True
    )

    results = []
    for index in ranked_indexes[:limit]:
        result = {
            "chunk_id": all_chunks[index]["chunk_id"],
            "document_title": all_chunks[index]["document_title"],
            "source": all_chunks[index]["source"],
            "text": all_chunks[index]["text"],
            "score": float(scores[index])
        }

        results.append(result)

    return results

