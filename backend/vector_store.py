
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct
)
from backend.config import BASE_DIR
from uuid import uuid5, NAMESPACE_URL

client = QdrantClient(
    path=str(BASE_DIR / "vector_db")
)

COLLECTION_NAME = "documents"


def initialize_collection():
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE
            )
        )


def store_chunks(chunks, embeddings):
    points = []

    for chunk, embedding in zip(chunks, embeddings):
        point_id = str(uuid5(
            NAMESPACE_URL,
            f"{chunk['source']}:{chunk['page']}:{chunk['chunk_id']}"
        ))

        points.append(
            PointStruct(
                id=point_id,
                vector=embedding,
                payload=chunk
            )
        )

    if points:
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )


def search_vectors(query_vector, limit=5):
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=limit
    ).points

    return [
        {
            "score": result.score,
            **result.payload
        }
        for result in results
    ]

from qdrant_client.models import (
    Filter,
    FieldCondition,
    MatchValue,
    FilterSelector
)


def delete_document_vectors(source):
    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=FilterSelector(
            filter=Filter(
                must=[
                    FieldCondition(
                        key="source",
                        match=MatchValue(value=str(source))
                    )
                ]
            )
        )
    )


def list_documents():
    documents = set()
    offset = None

    while True:
        points, offset = client.scroll(
            collection_name=COLLECTION_NAME,
            limit=100,
            offset=offset,
            with_payload=True,
            with_vectors=False
        )

        for point in points:
            documents.add(point.payload["source"])

        if offset is None:
            break

    return sorted(documents)

def get_all_chunks():
    chunks = []
    offset = None

    while True:
        points, offset = client.scroll(
            collection_name=COLLECTION_NAME,
            limit=100,
            offset=offset,
            with_payload=True,
            with_vectors=False
        )

        for point in points:
            chunks.append(point.payload)

        if offset is None:
            break

    return chunks
