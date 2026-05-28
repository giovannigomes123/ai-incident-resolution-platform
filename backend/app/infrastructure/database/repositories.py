from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.domain.entities import Incident, IncidentAnalysis, Postmortem
from app.domain.repositories import (
    AnalysisRepository,
    IncidentRepository,
    PostmortemRepository,
)
from app.domain.value_objects import IncidentStatus, Severity
from app.infrastructure.database.mappers import (
    analysis_to_model,
    incident_to_model,
    model_to_analysis,
    model_to_incident,
    model_to_postmortem,
    postmortem_to_model,
)
from app.infrastructure.database.models import (
    AnalysisModel,
    IncidentModel,
    PostmortemModel,
)


class SQLIncidentRepository(IncidentRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, incident: Incident) -> Incident:
        model = incident_to_model(incident)
        self.session.add(model)
        self.session.flush()
        return model_to_incident(model)

    def get(self, incident_id: UUID) -> Incident | None:
        m = self.session.get(IncidentModel, incident_id)
        return model_to_incident(m) if m else None

    def update(self, incident: Incident) -> Incident:
        m = self.session.get(IncidentModel, incident.id)
        if not m:
            raise ValueError(f"Incident {incident.id} not found")
        m.title = incident.title
        m.description = incident.description
        m.reporter = incident.reporter
        m.severity = incident.severity.value
        m.category = incident.category.value
        m.status = incident.status.value
        m.tags = incident.tags
        m.incident_metadata = incident.metadata
        m.resolved_at = incident.resolved_at
        self.session.flush()
        return model_to_incident(m)

    def list(
        self,
        *,
        status: IncidentStatus | None = None,
        severity: Severity | None = None,
        limit: int = 50,
        offset: int = 0,
        search: str | None = None,
    ) -> tuple[list[Incident], int]:
        stmt = select(IncidentModel)
        count_stmt = select(func.count()).select_from(IncidentModel)

        if status:
            stmt = stmt.where(IncidentModel.status == status.value)
            count_stmt = count_stmt.where(IncidentModel.status == status.value)
        if severity:
            stmt = stmt.where(IncidentModel.severity == severity.value)
            count_stmt = count_stmt.where(IncidentModel.severity == severity.value)
        if search:
            like = f"%{search}%"
            cond = or_(
                IncidentModel.title.ilike(like),
                IncidentModel.description.ilike(like),
            )
            stmt = stmt.where(cond)
            count_stmt = count_stmt.where(cond)

        stmt = stmt.order_by(IncidentModel.created_at.desc()).offset(offset).limit(limit)
        rows = self.session.execute(stmt).scalars().all()
        total = self.session.execute(count_stmt).scalar_one()
        return [model_to_incident(r) for r in rows], int(total)

    def count_open(self) -> int:
        stmt = select(func.count()).select_from(IncidentModel).where(
            IncidentModel.status.in_(["open", "analyzing"])
        )
        return int(self.session.execute(stmt).scalar_one())


class SQLAnalysisRepository(AnalysisRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, analysis: IncidentAnalysis) -> IncidentAnalysis:
        existing = (
            self.session.query(AnalysisModel)
            .filter(AnalysisModel.incident_id == analysis.incident_id)
            .first()
        )
        if existing:
            self.session.delete(existing)
            self.session.flush()
        model = analysis_to_model(analysis)
        self.session.add(model)
        self.session.flush()
        return model_to_analysis(model)

    def get_by_incident(self, incident_id: UUID) -> IncidentAnalysis | None:
        m = (
            self.session.query(AnalysisModel)
            .filter(AnalysisModel.incident_id == incident_id)
            .one_or_none()
        )
        return model_to_analysis(m) if m else None


class SQLPostmortemRepository(PostmortemRepository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, postmortem: Postmortem) -> Postmortem:
        existing = (
            self.session.query(PostmortemModel)
            .filter(PostmortemModel.incident_id == postmortem.incident_id)
            .first()
        )
        if existing:
            self.session.delete(existing)
            self.session.flush()
        model = postmortem_to_model(postmortem)
        self.session.add(model)
        self.session.flush()
        return model_to_postmortem(model)

    def get_by_incident(self, incident_id: UUID) -> Postmortem | None:
        m = (
            self.session.query(PostmortemModel)
            .filter(PostmortemModel.incident_id == incident_id)
            .one_or_none()
        )
        return model_to_postmortem(m) if m else None
