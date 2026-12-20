"""Semantic Q&A cache backed by a dedicated Qdrant collection."""

import os
import re
import uuid

from qdrant_client.models import Distance, PointStruct, VectorParams

from .embeddings import embed_text
from .qdrant_db import get_client

VECTOR_SIZE = 384
CACHE_COLLECTION_ENV = "QA_CACHE_COLLECTION_NAME"
DEFAULT_CACHE_COLLECTION = "smartquery_qa_cache"
DEFAULT_MATCH_THRESHOLD = 0.92

PHRASES = {
    "rag": ("retrieval-augmented generation", "retrieval augmented generation", "retrieval-augmented-generation"),
    "vector db": ("vector database", "vectordatabase", "vectordb", "vector-database", "vector-db"),
}


def _canonical_query(query):
    query = " ".join(query.casefold().split()).removesuffix("?").strip()
    query = re.sub(r"\bretrieval[\s\-‐‑‒–—]+augmented[\s\-‐‑‒–—]+generation\b", "rag", query)
    return re.sub(r"\bvector[\s_\-‐‑‒–—]*(?:database|db)\b", "vector db", query)


def _point_id(query):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, query))


def _lookup_ids(query):
    canonical = _canonical_query(query)
    variants = {canonical, " ".join(query.casefold().split())}
    for phrase, alternatives in PHRASES.items():
        pattern = re.compile(r"\b" + re.escape(phrase) + r"\b")
        variants.update(
            pattern.sub(alternative, variant)
            for variant in tuple(variants)
            for alternative in alternatives
        )
    variants.update(variant + "?" for variant in tuple(variants) if not variant.endswith("?"))
    return [_point_id(canonical), *(_point_id(v) for v in sorted(variants) if v != canonical)]


def _collection_name():
    return os.getenv(CACHE_COLLECTION_ENV, DEFAULT_CACHE_COLLECTION)


def _ensure_collection(client, name):
    if not client.collection_exists(collection_name=name):
        client.create_collection(
            collection_name=name,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
        )


def _embedding_vector(query):
    embedding = embed_text(query)
    return embedding.tolist() if hasattr(embedding, "tolist") else embedding


def find_cached_answer(query):
    client = get_client()
    collection = _collection_name()
    _ensure_collection(client, collection)

    ids = _lookup_ids(query)
    records = client.retrieve(collection_name=collection, ids=ids, with_payload=True, timeout=60)
    by_id = {str(record.id): record for record in records}
    for point_id in ids:
        record = by_id.get(point_id)
        if record and record.payload and record.payload.get("answer"):
            return {"answer": record.payload["answer"], "score": 1.0}

    result = client.query_points(
        collection_name=collection,
        query=_embedding_vector(_canonical_query(query)),
        limit=1,
        with_payload=True,
        timeout=60,
    )
    if not result.points:
        return None

    point = result.points[0]
    threshold = float(os.getenv("QA_CACHE_MATCH_THRESHOLD", DEFAULT_MATCH_THRESHOLD))
    if point.score < threshold:
        return None
    return {"answer": point.payload["answer"], "score": point.score}


def save_answer(query, answer):
    client = get_client()
    collection = _collection_name()
    _ensure_collection(client, collection)

    normalized_query = _canonical_query(query)
    point_id = _point_id(normalized_query)
    client.upsert(
        collection_name=collection,
        points=[
            PointStruct(
                id=point_id,
                vector=_embedding_vector(normalized_query),
                payload={"query": query, "answer": answer},
            )
        ],
        wait=True,
        timeout=60,
    )
