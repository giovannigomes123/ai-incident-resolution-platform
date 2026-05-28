"""Mapeamento entre entidades de domínio e modelos SQLAlchemy."""

from app.domain.entities import Incident, IncidentAnalysis, Postmortem
from app.domain.entities.incident import SimilarIncidentRef
from app.domain.value_objects import Category, IncidentStatus, Severity
from app.infrastructure.database.models import (
    AnalysisModel,
    IncidentModel,
    PostmortemModel,
)


def incident_to_model(incident: Incident) -> IncidentModel:
    return IncidentModel(
        id=incident.id,
        title=incident.title,
        description=incident.description,
        reporter=incident.reporter,
        severity=incident.severity.value,
        category=incident.category.value,
        status=incident.status.value,
        tags=incident.tags,
        incident_metadata=incident.metadata,
        created_at=incident.created_at,
        resolved_at=incident.resolved_at,
    )


def model_to_incident(m: IncidentModel) -> Incident:
    return Incident(
        id=m.id,
        title=m.title,
        description=m.description,
        reporter=m.reporter,
        severity=Severity(m.severity),
        category=Category(m.category),
        status=IncidentStatus(m.status),
        tags=list(m.tags or []),
        metadata=dict(m.incident_metadata or {}),
        created_at=m.created_at,
        resolved_at=m.resolved_at,
    )


def analysis_to_model(a: IncidentAnalysis) -> AnalysisModel:
    return AnalysisModel(
        id=a.id,
        incident_id=a.incident_id,
        root_cause=a.root_cause,
        confidence=a.confidence,
        fixes=a.fixes,
        timeline=a.timeline,
        similar=[
            {
                "incident_id": str(s.incident_id),
                "title": s.title,
                "score": s.score,
                "summary": s.summary,
            }
            for s in a.similar
        ],
        summary=a.summary,
        created_at=a.created_at,
    )


def model_to_analysis(m: AnalysisModel) -> IncidentAnalysis:
    from uuid import UUID

    return IncidentAnalysis(
        id=m.id,
        incident_id=m.incident_id,
        root_cause=m.root_cause,
        confidence=m.confidence,
        fixes=list(m.fixes or []),
        timeline=list(m.timeline or []),
        similar=[
            SimilarIncidentRef(
                incident_id=UUID(s["incident_id"]),
                title=s["title"],
                score=s["score"],
                summary=s["summary"],
            )
            for s in (m.similar or [])
        ],
        summary=m.summary or "",
        created_at=m.created_at,
    )


def postmortem_to_model(p: Postmortem) -> PostmortemModel:
    return PostmortemModel(
        id=p.id,
        incident_id=p.incident_id,
        title=p.title,
        markdown=p.markdown,
        impact=p.impact,
        detection=p.detection,
        response=p.response,
        root_cause=p.root_cause,
        lessons_learned=p.lessons_learned,
        action_items=p.action_items,
        created_at=p.created_at,
    )


def model_to_postmortem(m: PostmortemModel) -> Postmortem:
    return Postmortem(
        id=m.id,
        incident_id=m.incident_id,
        title=m.title,
        markdown=m.markdown,
        impact=m.impact or "",
        detection=m.detection or "",
        response=m.response or "",
        root_cause=m.root_cause or "",
        lessons_learned=list(m.lessons_learned or []),
        action_items=list(m.action_items or []),
        created_at=m.created_at,
    )
