import os
from .embeddings import embed_text
from .qdrant_db import get_client, index_documents

def dense_search(user_query, limit):
    client = get_client()
    collection_name = os.getenv('collection-name') or os.getenv('COLLECTION_NAME', 'documents')
    if not collection_name:
        raise ValueError("Collection name is not set in the environment variables.")

    if not client.collection_exists(collection_name=collection_name):
        index_documents()
    
    embed_query = embed_text(user_query)
    result = client.query_points(
        collection_name=collection_name,
        query=embed_query.tolist(),
        limit=limit,
        with_payload=True,
        timeout=60
    )
    
    results = []
    for point in result.points:
        result_item = {
            "chunk_id": point.payload["chunk_id"],
            "document_title": point.payload["document_title"],
            "source": point.payload["source"],
            "text": point.payload["text"],
            "score": point.score
        }

        results.append(result_item)

    return results


def dense_search_with_embedding(embedding, limit):
    client = get_client()
    collection_name = os.getenv('collection-name') or os.getenv('COLLECTION_NAME', 'documents')
    if not collection_name:
        raise ValueError("Collection name is not set in the environment variables.")

    if not client.collection_exists(collection_name=collection_name):
        index_documents()

    result = client.query_points(
        collection_name=collection_name,
        query=embedding.tolist() if hasattr(embedding, "tolist") else embedding,
        limit=limit,
        with_payload=True,
        timeout=60
    )

    results = []
    for point in result.points:
        result_item = {
            "chunk_id": point.payload["chunk_id"],
            "document_title": point.payload["document_title"],
            "source": point.payload["source"],
            "text": point.payload["text"],
            "score": point.score
        }

        results.append(result_item)

    return results
