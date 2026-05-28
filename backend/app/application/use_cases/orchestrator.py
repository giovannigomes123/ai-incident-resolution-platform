"""Orquestrador da pipeline de resolução de incidentes.

Encadeia Intake → Memory → Diagnostics → Resolution → Postmortem,
persiste cada saída e atualiza a memória vetorial.
"""

from dataclasses import dataclass
from datetime import datetime
from uuid import uuid4

from app.core.logging import get_logger
from app.domain.entities import Incident, IncidentAnalysis, Postmortem
from app.domain.entities.incident import SimilarIncidentRef
from app.domain.repositories import (
    AnalysisRepository,
    IncidentRepository,
    PostmortemRepository,
    VectorMemory,
)
from app.domain.value_objects import IncidentStatus
from app.infrastructure.agents import (
    DiagnosticsAgent,
    IntakeAgent,
    MemoryAgent,
    PostmortemAgent,
    ResolutionAgent,
)

logger = get_logger(__name__)


@dataclass
class PipelineResult:
    incident: Incident
    analysis: IncidentAnalysis
    postmortem: Postmortem


class IncidentPipeline:
    def __init__(
        self,
        *,
        incidents: IncidentRepository,
        analyses: AnalysisRepository,
        postmortems: PostmortemRepository,
        memory: VectorMemory,
        intake: IntakeAgent,
        memory_agent: MemoryAgent,
        diagnostics: DiagnosticsAgent,
        resolution: ResolutionAgent,
        postmortem_agent: PostmortemAgent,
    ) -> None:
        self.incidents = incidents
        self.analyses = analyses
        self.postmortems = postmortems
        self.memory = memory
        self.intake = intake
        self.memory_agent = memory_agent
        self.diagnostics = diagnostics
        self.resolution = resolution
        self.postmortem_agent = postmortem_agent

    def run(
        self,
        *,
        raw_title: str,
        raw_description: str,
        reporter: str,
        tags: list[str] | None = None,
    ) -> PipelineResult:
        logger.info("pipeline.start", title=raw_title)

        # 1. INTAKE
        intake_out = self.intake.run(
            raw_title=raw_title,
            raw_description=raw_description,
            reporter=reporter,
        )

        incident = Incident.new(
            title=intake_out.title,
            description=intake_out.normalized_description or raw_description,
            reporter=reporter,
            severity=intake_out.severity,
            category=intake_out.category,
            tags=list({*(tags or []), *intake_out.tags}),
        )
        incident.metadata = {
            "affected_systems": intake_out.affected_systems,
            "raw_title": raw_title,
        }
        incident.status = IncidentStatus.ANALYZING
        incident = self.incidents.add(incident)

        # 2. MEMORY (RAG)
        memory_out = self.memory_agent.run(
            text=f"{incident.title}\n{incident.description}",
            top_k=5,
            exclude_ids=[incident.id],
        )

        # 3. DIAGNOSTICS
        diag = self.diagnostics.run(
            title=incident.title,
            description=incident.description,
            category=incident.category.value,
            severity=incident.severity.value,
            similar=memory_out.similar,
        )

        # 4. RESOLUTION
        resol = self.resolution.run(
            title=incident.title,
            description=incident.description,
            category=incident.category.value,
            severity=incident.severity.value,
            root_cause=diag.root_cause,
            evidence=diag.evidence,
        )

        analysis = IncidentAnalysis(
            id=uuid4(),
            incident_id=incident.id,
            root_cause=diag.root_cause,
            confidence=diag.confidence,
            fixes=[f.model_dump() for f in resol.fixes],
            timeline=[t.model_dump() for t in diag.timeline],
            similar=[
                SimilarIncidentRef(
                    incident_id=s.incident_id,
                    title=s.title,
                    score=s.score,
                    summary=s.summary,
                )
                for s in memory_out.similar
            ],
            summary=diag.summary,
        )
        analysis = self.analyses.add(analysis)

        # 5. POSTMORTEM
        pm_out = self.postmortem_agent.run(
            title=incident.title,
            description=incident.description,
            severity=incident.severity.value,
            category=incident.category.value,
            diagnostics=diag,
            resolution=resol,
        )

        postmortem = Postmortem(
            id=uuid4(),
            incident_id=incident.id,
            title=pm_out.title,
            markdown=pm_out.markdown,
            impact=pm_out.impact,
            detection=pm_out.detection,
            response=pm_out.response,
            root_cause=pm_out.root_cause,
            lessons_learned=pm_out.lessons_learned,
            action_items=[a.model_dump() for a in pm_out.action_items],
        )
        postmortem = self.postmortems.add(postmortem)

        # Atualiza estado + memória vetorial
        incident.status = IncidentStatus.RESOLVED
        incident.resolved_at = datetime.utcnow()
        incident = self.incidents.update(incident)

        self.memory.upsert(
            incident_id=incident.id,
            text=f"{incident.title}\n{incident.description}",
            metadata={
                "title": incident.title,
                "severity": incident.severity.value,
                "category": incident.category.value,
                "root_cause": diag.root_cause,
            },
        )

        logger.info(
            "pipeline.complete",
            incident_id=str(incident.id),
            confidence=diag.confidence,
        )
        return PipelineResult(incident=incident, analysis=analysis, postmortem=postmortem)
