from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.use_cases.metrics import MetricsService
from app.application.use_cases.orchestrator import IncidentPipeline
from app.core.database import SessionLocal
from app.domain.repositories import (
    AnalysisRepository,
    IncidentRepository,
    PostmortemRepository,
    VectorMemory,
)
from app.infrastructure.agents import (
    DiagnosticsAgent,
    IntakeAgent,
    MemoryAgent,
    PostmortemAgent,
    ResolutionAgent,
)
from app.infrastructure.database.repositories import (
    SQLAnalysisRepository,
    SQLIncidentRepository,
    SQLPostmortemRepository,
)
from app.infrastructure.llm.openai_client import get_openai_client
from app.infrastructure.vector.pinecone_client import get_vector_memory


def get_session() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_incident_repo(session: Session = Depends(get_session)) -> IncidentRepository:
    return SQLIncidentRepository(session)


def get_analysis_repo(session: Session = Depends(get_session)) -> AnalysisRepository:
    return SQLAnalysisRepository(session)


def get_postmortem_repo(session: Session = Depends(get_session)) -> PostmortemRepository:
    return SQLPostmortemRepository(session)


def get_memory() -> VectorMemory:
    return get_vector_memory()


def get_metrics_service(session: Session = Depends(get_session)) -> MetricsService:
    return MetricsService(session)


def get_pipeline(
    session: Session = Depends(get_session),
    memory: VectorMemory = Depends(get_memory),
) -> IncidentPipeline:
    llm = get_openai_client()
    return IncidentPipeline(
        incidents=SQLIncidentRepository(session),
        analyses=SQLAnalysisRepository(session),
        postmortems=SQLPostmortemRepository(session),
        memory=memory,
        intake=IntakeAgent(llm),
        memory_agent=MemoryAgent(memory),
        diagnostics=DiagnosticsAgent(llm),
        resolution=ResolutionAgent(llm),
        postmortem_agent=PostmortemAgent(llm),
    )
