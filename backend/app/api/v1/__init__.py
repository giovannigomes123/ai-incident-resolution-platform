from fastapi import APIRouter

from app.api.v1 import incidents, metrics

router = APIRouter(prefix="/api/v1")
router.include_router(incidents.router)
router.include_router(metrics.router)
