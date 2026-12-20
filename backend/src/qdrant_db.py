import os

from qdrant_client import QdrantClient


def get_client():
    endpoint = os.getenv("QDRANT_URL") or os.getenv("Endpoint")
    api_key = os.getenv("QDRANT_API_KEY") or os.getenv("cluster-api-key")
    if not endpoint:
        raise ValueError("Set QDRANT_URL in the environment.")
    return QdrantClient(url=endpoint, api_key=api_key, timeout=60)
