from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.api.deps import (
    get_analysis_repo,
    get_incident_repo,
    get_pipeline,
    get_postmortem_repo,
)
from app.application.dto import (
    AnalysisResponse,
    CreateIncidentRequest,
    IncidentDetailResponse,
    IncidentListResponse,
    IncidentResponse,
    PostmortemResponse,
    SimilarIncidentResponse,
)
from app.application.use_cases.orchestrator import IncidentPipeline
from app.application.use_cases.pdf_export import postmortem_pdf
from app.domain.entities import Incident, IncidentAnalysis, Postmortem
from app.domain.repositories import (
    AnalysisRepository,
    IncidentRepository,
    PostmortemRepository,
)
from app.domain.value_objects import IncidentStatus, Severity

router = APIRouter(prefix="/incidents", tags=["incidents"])


def _to_response(incident: Incident) -> IncidentResponse:
    return IncidentResponse(
        id=incident.id,
        title=incident.title,
        description=incident.description,
        reporter=incident.reporter,
        severity=incident.severity,
        severity_label=incident.severity.label,
        category=incident.category,
        status=incident.status,
        tags=incident.tags,
        created_at=incident.created_at,
        resolved_at=incident.resolved_at,
        duration_minutes=incident.duration_minutes,
    )


def _analysis_to_response(a: IncidentAnalysis) -> AnalysisResponse:
    return AnalysisResponse(
        id=a.id,
        incident_id=a.incident_id,
        root_cause=a.root_cause,
        confidence=a.confidence,
        summary=a.summary,
        fixes=a.fixes,
        timeline=a.timeline,
        similar=[
            SimilarIncidentResponse(
                incident_id=s.incident_id,
                title=s.title,
                score=s.score,
                summary=s.summary,
            )
            for s in a.similar
        ],
        created_at=a.created_at,
    )


def _postmortem_to_response(p: Postmortem) -> PostmortemResponse:
    return PostmortemResponse(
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


@router.post("", status_code=status.HTTP_201_CREATED, response_model=IncidentDetailResponse)
def create_incident(
    payload: CreateIncidentRequest,
    pipeline: IncidentPipeline = Depends(get_pipeline),
) -> IncidentDetailResponse:
    """Cria um incidente e dispara a pipeline completa."""
    result = pipeline.run(
        raw_title=payload.title,
        raw_description=payload.description,
        reporter=payload.reporter,
        tags=payload.tags,
    )
    return IncidentDetailResponse(
        incident=_to_response(result.incident),
        analysis=_analysis_to_response(result.analysis),
        postmortem=_postmortem_to_response(result.postmortem),
    )


@router.get("", response_model=IncidentListResponse)
def list_incidents(
    status_filter: IncidentStatus | None = Query(None, alias="status"),
    severity: Severity | None = Query(None),
    search: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    repo: IncidentRepository = Depends(get_incident_repo),
) -> IncidentListResponse:
    items, total = repo.list(
        status=status_filter,
        severity=severity,
        limit=limit,
        offset=offset,
        search=search,
    )
    return IncidentListResponse(
        items=[_to_response(i) for i in items],
        total=total,
    )


@router.get("/{incident_id}", response_model=IncidentDetailResponse)
def get_incident(
    incident_id: UUID,
    incidents: IncidentRepository = Depends(get_incident_repo),
    analyses: AnalysisRepository = Depends(get_analysis_repo),
    postmortems: PostmortemRepository = Depends(get_postmortem_repo),
) -> IncidentDetailResponse:
    incident = incidents.get(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    analysis = analyses.get_by_incident(incident_id)
    postmortem = postmortems.get_by_incident(incident_id)
    return IncidentDetailResponse(
        incident=_to_response(incident),
        analysis=_analysis_to_response(analysis) if analysis else None,
        postmortem=_postmortem_to_response(postmortem) if postmortem else None,
    )


@router.post("/{incident_id}/reanalyze", response_model=IncidentDetailResponse)
def reanalyze(
    incident_id: UUID,
    incidents: IncidentRepository = Depends(get_incident_repo),
    pipeline: IncidentPipeline = Depends(get_pipeline),
) -> IncidentDetailResponse:
    existing = incidents.get(incident_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Incident not found")
    result = pipeline.run(
        raw_title=existing.title,
        raw_description=existing.description,
        reporter=existing.reporter,
        tags=existing.tags,
    )
    return IncidentDetailResponse(
        incident=_to_response(result.incident),
        analysis=_analysis_to_response(result.analysis),
        postmortem=_postmortem_to_response(result.postmortem),
    )


@router.get("/{incident_id}/postmortem.pdf")
def export_postmortem_pdf(
    incident_id: UUID,
    incidents: IncidentRepository = Depends(get_incident_repo),
    postmortems: PostmortemRepository = Depends(get_postmortem_repo),
) -> Response:
    incident = incidents.get(incident_id)
    postmortem = postmortems.get_by_incident(incident_id)
    if not incident or not postmortem:
        raise HTTPException(status_code=404, detail="Postmortem not found")
    pdf_bytes = postmortem_pdf(incident, postmortem)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="postmortem-{incident_id}.pdf"'
        },
    )
