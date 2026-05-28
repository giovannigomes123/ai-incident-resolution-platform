from typing import Any
from uuid import UUID

from pinecone import Pinecone, ServerlessSpec

from app.core.config import settings
from app.core.logging import get_logger
from app.domain.repositories import VectorMemory
from app.infrastructure.llm.openai_client import get_openai_client

logger = get_logger(__name__)


class PineconeMemory(VectorMemory):
    def __init__(self) -> None:
        self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        self.index_name = settings.PINECONE_INDEX
        self._ensure_index()
        self.index = self.pc.Index(self.index_name)
        self.openai = get_openai_client()

    def _ensure_index(self) -> None:
        try:
            existing = set(self.pc.list_indexes().names())
        except AttributeError:
            existing = {
                (i.get("name") if isinstance(i, dict) else getattr(i, "name", None))
                for i in self.pc.list_indexes()
            }
        if self.index_name not in existing:
            logger.info("pinecone.create_index", name=self.index_name)
            self.pc.create_index(
                name=self.index_name,
                dimension=settings.PINECONE_DIMENSION,
                metric="cosine",
                spec=ServerlessSpec(
                    cloud=settings.PINECONE_CLOUD,
                    region=settings.PINECONE_REGION,
                ),
            )

    def upsert(self, *, incident_id: UUID, text: str, metadata: dict[str, Any]) -> None:
        vector = self.openai.embed(text)
        payload = {k: v for k, v in metadata.items() if v is not None}
        payload["text"] = text[:1500]
        self.index.upsert(vectors=[(str(incident_id), vector, payload)])

    def search(
        self,
        *,
        text: str,
        top_k: int = 5,
        exclude_ids: list[UUID] | None = None,
    ) -> list[dict[str, Any]]:
        vector = self.openai.embed(text)
        result = self.index.query(
            vector=vector,
            top_k=top_k + (len(exclude_ids or [])),
            include_metadata=True,
        )
        exclude = {str(i) for i in (exclude_ids or [])}
        hits: list[dict[str, Any]] = []
        for match in result.get("matches", []):
            if match["id"] in exclude:
                continue
            hits.append({
                "id": match["id"],
                "score": float(match["score"]),
                "metadata": match.get("metadata", {}),
            })
            if len(hits) >= top_k:
                break
        return hits

    def delete(self, incident_id: UUID) -> None:
        self.index.delete(ids=[str(incident_id)])


_memory: PineconeMemory | None = None


def get_vector_memory() -> PineconeMemory:
    global _memory
    if _memory is None:
        _memory = PineconeMemory()
    return _memory
