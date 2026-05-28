from uuid import UUID

from pydantic import BaseModel, Field

from app.core.logging import get_logger
from app.domain.repositories import VectorMemory

logger = get_logger(__name__)


class SimilarHit(BaseModel):
    incident_id: UUID
    title: str
    score: float
    summary: str
    severity: str | None = None
    category: str | None = None
    root_cause: str | None = None


class MemoryOutput(BaseModel):
    similar: list[SimilarHit] = Field(default_factory=list)


class MemoryAgent:
    """Não usa LLM diretamente: faz RAG (embed + busca vetorial)."""

    name = "memory"

    def __init__(self, vector_memory: VectorMemory) -> None:
        self.vector_memory = vector_memory

    def run(
        self,
        *,
        text: str,
        top_k: int = 5,
        exclude_ids: list[UUID] | None = None,
    ) -> MemoryOutput:
        hits = self.vector_memory.search(
            text=text, top_k=top_k, exclude_ids=exclude_ids
        )
        logger.info("memory.search", hits=len(hits), top_k=top_k)
        out: list[SimilarHit] = []
        for h in hits:
            meta = h.get("metadata", {})
            try:
                out.append(
                    SimilarHit(
                        incident_id=UUID(h["id"]),
                        title=meta.get("title", "Untitled"),
                        score=h["score"],
                        summary=meta.get("text", "")[:280],
                        severity=meta.get("severity"),
                        category=meta.get("category"),
                        root_cause=meta.get("root_cause"),
                    )
                )
            except (ValueError, KeyError) as exc:
                logger.warning("memory.bad_hit", error=str(exc), hit=h)
        return MemoryOutput(similar=out)
