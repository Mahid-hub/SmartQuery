import os
from qdrant_client import QdrantClient

def get_client():
    endpoint = os.getenv("QDRANT_URL")
    api_key = os.getenv("QDRANT_API_KEY")
    if not endpoint:
        raise ValueError("Set QDRANT_URL in the environment.")
    return QdrantClient(url=endpoint, api_key=api_key, timeout=60)
