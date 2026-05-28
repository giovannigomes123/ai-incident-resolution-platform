from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.value_objects import Category, IncidentStatus, Severity


class CreateIncidentRequest(BaseModel):
    title: str
    description: str
    reporter: str = "anonymous"
    tags: list[str] = Field(default_factory=list)


class IncidentResponse(BaseModel):
    id: UUID
    title: str
    description: str
    reporter: str
    severity: Severity
    severity_label: str
    category: Category
    status: IncidentStatus
    tags: list[str]
    created_at: datetime
    resolved_at: datetime | None
    duration_minutes: int | None


class SimilarIncidentResponse(BaseModel):
    incident_id: UUID
    title: str
    score: float
    summary: str


class AnalysisResponse(BaseModel):
    id: UUID
    incident_id: UUID
    root_cause: str
    confidence: float
    summary: str
    fixes: list[dict[str, Any]]
    timeline: list[dict[str, Any]]
    similar: list[SimilarIncidentResponse]
    created_at: datetime


class PostmortemResponse(BaseModel):
    id: UUID
    incident_id: UUID
    title: str
    markdown: str
    impact: str
    detection: str
    response: str
    root_cause: str
    lessons_learned: list[str]
    action_items: list[dict[str, Any]]
    created_at: datetime


class IncidentDetailResponse(BaseModel):
    incident: IncidentResponse
    analysis: AnalysisResponse | None = None
    postmortem: PostmortemResponse | None = None


class IncidentListResponse(BaseModel):
    items: list[IncidentResponse]
    total: int


class MetricsOverviewResponse(BaseModel):
    total_incidents: int
    open_incidents: int
    resolved_incidents: int
    avg_resolution_minutes: float | None
    by_severity: dict[str, int]
    by_category: dict[str, int]
    incidents_last_7_days: list[dict[str, Any]]


class TopCauseResponse(BaseModel):
    root_cause: str
    count: int
    avg_confidence: float
