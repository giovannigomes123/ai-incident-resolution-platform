from fastapi import APIRouter, Depends, Query

from app.api.deps import get_metrics_service
from app.application.dto import MetricsOverviewResponse, TopCauseResponse
from app.application.use_cases.metrics import MetricsService

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/overview", response_model=MetricsOverviewResponse)
def overview(service: MetricsService = Depends(get_metrics_service)) -> MetricsOverviewResponse:
    return service.overview()


@router.get("/top-causes", response_model=list[TopCauseResponse])
def top_causes(
    limit: int = Query(10, ge=1, le=50),
    service: MetricsService = Depends(get_metrics_service),
) -> list[TopCauseResponse]:
    return service.top_causes(limit=limit)


@router.get("/mttr")
def mttr(service: MetricsService = Depends(get_metrics_service)) -> dict[str, float | None]:
    return service.mttr_by_severity()
