
from qdrant_client import QdrantClient, models

from backend.core.config import get_settings


def get_qdrant_client() -> QdrantClient:
    settings = get_settings()

    return QdrantClient(url=settings.qdrant_url)


def create_collection(
    client: QdrantClient,
    collection_name: str,
    vector_size: int,
) -> None:
    if client.collection_exists(collection_name):
        return

    client.create_collection(
        collection_name=collection_name,
        vectors_config={
            "dense": models.VectorParams(
                size=vector_size,
                distance=models.Distance.COSINE,
            )
        },
    )
