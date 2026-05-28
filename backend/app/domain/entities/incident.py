from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from app.domain.value_objects import Category, IncidentStatus, Severity


@dataclass
class Incident:
    id: UUID
    title: str
    description: str
    reporter: str
    severity: Severity
    category: Category
    status: IncidentStatus
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    resolved_at: datetime | None = None

    @classmethod
    def new(
        cls,
        title: str,
        description: str,
        reporter: str,
        severity: Severity = Severity.SEV3,
        category: Category = Category.OTHER,
        tags: list[str] | None = None,
    ) -> "Incident":
        return cls(
            id=uuid4(),
            title=title,
            description=description,
            reporter=reporter,
            severity=severity,
            category=category,
            status=IncidentStatus.OPEN,
            tags=tags or [],
        )

    @property
    def duration_minutes(self) -> int | None:
        if self.resolved_at is None:
            return None
        delta = self.resolved_at - self.created_at
        return int(delta.total_seconds() // 60)


@dataclass
class SimilarIncidentRef:
    incident_id: UUID
    title: str
    score: float
    summary: str


@dataclass
class IncidentAnalysis:
    id: UUID
    incident_id: UUID
    root_cause: str
    confidence: float
    fixes: list[dict[str, Any]]
    timeline: list[dict[str, Any]]
    similar: list[SimilarIncidentRef]
    summary: str
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Postmortem:
    id: UUID
    incident_id: UUID
    markdown: str
    title: str
    impact: str
    detection: str
    response: str
    root_cause: str
    lessons_learned: list[str]
    action_items: list[dict[str, Any]]
    created_at: datetime = field(default_factory=datetime.utcnow)
