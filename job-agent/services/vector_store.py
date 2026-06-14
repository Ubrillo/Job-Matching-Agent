import uuid
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from pydantic_settings import BaseSettings
from models.schemas import JobDetail


class Settings(BaseSettings):
    qdrant_url: str = "http://localhost:6333"

    class Config:
        env_file = ".env",
        extra = "ignore"

settings = Settings()

COLLECTION = "jobs"
client = QdrantClient(url=settings.qdrant_url)


def ensure_collection(vector_size: int = 1536):
    collections = [c.name for c in client.get_collections().collections]

    if COLLECTION not in collections:
        client.create_collection(
            collection_name=COLLECTION,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )

def upsert_job(job: JobDetail, vector: list[float]):
    point_id = str(uuid.uuid5(uuid.NAMESPACE_URL, job.url))

    client.upsert(
        collection_name=COLLECTION,
        points=[
            PointStruct(
                id=point_id,
                vector=vector,
                payload=job.model_dump(),
            )
        ],
    )

def search_jobs(vector: list[float], limit: int = 30) -> list[dict]:
    results = client.query_points(
        collection_name=COLLECTION,
        query=vector,
        limit=limit,
        with_payload=True,
    )
    return [
        {
            "score": point.score,
            "job": point.payload,
        }
        for point in results.points
    ]