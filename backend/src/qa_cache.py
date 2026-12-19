"""Semantic Q&A cache backed by a dedicated Qdrant collection."""

import os
import uuid

from qdrant_client.models import Distance, PointStruct, VectorParams

from .embeddings import embed_text
from .qdrant_db import get_client

VECTOR_SIZE = 384
CACHE_COLLECTION_ENV = "QA_CACHE_COLLECTION_NAME"
DEFAULT_CACHE_COLLECTION = "smartquery_qa_cache"
DEFAULT_MATCH_THRESHOLD = 0.92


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

    result = client.query_points(
        collection_name=collection,
        query=_embedding_vector(query),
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

    normalized_query = " ".join(query.casefold().split())
    point_id = str(uuid.uuid5(uuid.NAMESPACE_URL, normalized_query))
    client.upsert(
        collection_name=collection,
        points=[
            PointStruct(
                id=point_id,
                vector=_embedding_vector(query),
                payload={"query": query, "answer": answer},
            )
        ],
        wait=True,
        timeout=60,
    )
