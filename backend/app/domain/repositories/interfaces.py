from abc import ABC, abstractmethod
from typing import Any
from uuid import UUID

from app.domain.entities import Incident, IncidentAnalysis, Postmortem
from app.domain.value_objects import IncidentStatus, Severity


class IncidentRepository(ABC):
    @abstractmethod
    def add(self, incident: Incident) -> Incident: ...

    @abstractmethod
    def get(self, incident_id: UUID) -> Incident | None: ...

    @abstractmethod
    def update(self, incident: Incident) -> Incident: ...

    @abstractmethod
    def list(
        self,
        *,
        status: IncidentStatus | None = None,
        severity: Severity | None = None,
        limit: int = 50,
        offset: int = 0,
        search: str | None = None,
    ) -> tuple[list[Incident], int]: ...

    @abstractmethod
    def count_open(self) -> int: ...


class AnalysisRepository(ABC):
    @abstractmethod
    def add(self, analysis: IncidentAnalysis) -> IncidentAnalysis: ...

    @abstractmethod
    def get_by_incident(self, incident_id: UUID) -> IncidentAnalysis | None: ...


class PostmortemRepository(ABC):
    @abstractmethod
    def add(self, postmortem: Postmortem) -> Postmortem: ...

    @abstractmethod
    def get_by_incident(self, incident_id: UUID) -> Postmortem | None: ...


class VectorMemory(ABC):
    """Abstrai o vector DB. Pode ser Pinecone, pgvector, Qdrant..."""

    @abstractmethod
    def upsert(
        self,
        *,
        incident_id: UUID,
        text: str,
        metadata: dict[str, Any],
    ) -> None: ...

    @abstractmethod
    def search(
        self,
        *,
        text: str,
        top_k: int = 5,
        exclude_ids: list[UUID] | None = None,
    ) -> list[dict[str, Any]]: ...

    @abstractmethod
    def delete(self, incident_id: UUID) -> None: ...
