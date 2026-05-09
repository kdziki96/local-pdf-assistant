import atexit
from typing import List, Optional, Set

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    FilterSelector,
    MatchValue,
    PointStruct,
    VectorParams,
)

from pdf_rag.core.config import QDRANT_COLLECTION, QDRANT_PATH, QDRANT_URL
from pdf_rag.core.schemas import DocumentChunk
from pdf_rag.parsing.text_utils import point_id
from pdf_rag.services.ollama_client import ollama_embed


def create_qdrant_client() -> QdrantClient:
    if QDRANT_URL:
        return QdrantClient(url=QDRANT_URL)

    QDRANT_PATH.mkdir(parents=True, exist_ok=True)
    return QdrantClient(path=str(QDRANT_PATH))


qdrant = create_qdrant_client()


def close_qdrant() -> None:
    qdrant.close()


atexit.register(close_qdrant)


def collection_exists() -> bool:
    existing = {c.name for c in qdrant.get_collections().collections}
    return QDRANT_COLLECTION in existing


def ensure_collection() -> None:
    if collection_exists():
        return

    probe_vector = ollama_embed(["test"])[0]
    qdrant.create_collection(
        collection_name=QDRANT_COLLECTION,
        vectors_config=VectorParams(size=len(probe_vector), distance=Distance.COSINE),
    )


def reset_collection() -> None:
    if collection_exists():
        qdrant.delete_collection(collection_name=QDRANT_COLLECTION)


def count_indexed_chunks() -> Optional[int]:
    if not collection_exists():
        return 0

    result = qdrant.count(collection_name=QDRANT_COLLECTION, exact=True)
    return int(result.count)


def file_filter(file_name: str) -> Filter:
    return Filter(
        must=[
            FieldCondition(
                key="file_name",
                match=MatchValue(value=file_name),
            )
        ]
    )


def delete_file_points(file_name: str) -> None:
    if not collection_exists():
        return

    qdrant.delete(
        collection_name=QDRANT_COLLECTION,
        points_selector=FilterSelector(filter=file_filter(file_name)),
        wait=True,
    )


def indexed_file_names() -> Set[str]:
    if not collection_exists():
        return set()

    names: Set[str] = set()
    offset = None

    while True:
        points, offset = qdrant.scroll(
            collection_name=QDRANT_COLLECTION,
            limit=256,
            offset=offset,
            with_payload=True,
            with_vectors=False,
        )

        for point in points:
            payload = point.payload or {}
            file_name = payload.get("file_name")
            if file_name:
                names.add(str(file_name))

        if offset is None:
            break

    return names


def delete_stale_file_points(current_file_names: Set[str]) -> None:
    for file_name in indexed_file_names() - current_file_names:
        delete_file_points(file_name)


def build_points(chunks: List[DocumentChunk]) -> List[PointStruct]:
    if not chunks:
        return []

    texts = [c.text_normalized for c in chunks]
    vectors = ollama_embed(texts)

    points: List[PointStruct] = []
    for chunk, vector in zip(chunks, vectors):
        points.append(
            PointStruct(
                id=point_id(
                    file_name=chunk.file_name,
                    page=chunk.page,
                    text=chunk.text_normalized,
                ),
                vector=vector,
                payload={
                    "file_name": chunk.file_name,
                    "page": chunk.page,
                    "text_raw": chunk.text_raw,
                    "text_normalized": chunk.text_normalized,
                },
            )
        )

    return points
