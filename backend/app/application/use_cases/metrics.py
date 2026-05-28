from collections import Counter, defaultdict
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.application.dto import MetricsOverviewResponse, TopCauseResponse
from app.infrastructure.database.models import AnalysisModel, IncidentModel


class MetricsService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def overview(self) -> MetricsOverviewResponse:
        total = self.session.execute(select(func.count()).select_from(IncidentModel)).scalar_one()

        open_count = self.session.execute(
            select(func.count())
            .select_from(IncidentModel)
            .where(IncidentModel.status.in_(["open", "analyzing"]))
        ).scalar_one()

        resolved_count = self.session.execute(
            select(func.count())
            .select_from(IncidentModel)
            .where(IncidentModel.status.in_(["resolved", "closed"]))
        ).scalar_one()

        durations = self.session.execute(
            select(IncidentModel.created_at, IncidentModel.resolved_at).where(
                IncidentModel.resolved_at.is_not(None)
            )
        ).all()
        if durations:
            total_minutes = sum(
                (r.resolved_at - r.created_at).total_seconds() / 60 for r in durations
            )
            avg = total_minutes / len(durations)
        else:
            avg = None

        sev_rows = self.session.execute(
            select(IncidentModel.severity, func.count()).group_by(IncidentModel.severity)
        ).all()
        cat_rows = self.session.execute(
            select(IncidentModel.category, func.count()).group_by(IncidentModel.category)
        ).all()

        cutoff = datetime.utcnow() - timedelta(days=7)
        recent_rows = self.session.execute(
            select(IncidentModel.created_at, IncidentModel.severity).where(
                IncidentModel.created_at >= cutoff
            )
        ).all()
        bucket: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        for r in recent_rows:
            day = r.created_at.date().isoformat()
            bucket[day][r.severity] += 1
            bucket[day]["total"] += 1

        last_7: list[dict[str, Any]] = []
        for offset in range(6, -1, -1):
            d = (datetime.utcnow() - timedelta(days=offset)).date().isoformat()
            row = bucket.get(d, {})
            last_7.append({
                "date": d,
                "total": row.get("total", 0),
                "SEV1": row.get("SEV1", 0),
                "SEV2": row.get("SEV2", 0),
                "SEV3": row.get("SEV3", 0),
                "SEV4": row.get("SEV4", 0),
            })

        return MetricsOverviewResponse(
            total_incidents=int(total),
            open_incidents=int(open_count),
            resolved_incidents=int(resolved_count),
            avg_resolution_minutes=round(avg, 1) if avg is not None else None,
            by_severity={k: int(v) for k, v in sev_rows},
            by_category={k: int(v) for k, v in cat_rows},
            incidents_last_7_days=last_7,
        )

    def top_causes(self, limit: int = 10) -> list[TopCauseResponse]:
        rows = self.session.execute(
            select(AnalysisModel.root_cause, AnalysisModel.confidence)
        ).all()
        counter: Counter[str] = Counter()
        conf_sum: dict[str, float] = defaultdict(float)
        for cause, conf in rows:
            key = (cause or "").strip()[:140]
            if not key:
                continue
            counter[key] += 1
            conf_sum[key] += float(conf or 0)
        top = counter.most_common(limit)
        return [
            TopCauseResponse(
                root_cause=k,
                count=v,
                avg_confidence=round(conf_sum[k] / v, 2),
            )
            for k, v in top
        ]

    def mttr_by_severity(self) -> dict[str, float | None]:
        rows = self.session.execute(
            select(IncidentModel.severity, IncidentModel.created_at, IncidentModel.resolved_at).where(
                IncidentModel.resolved_at.is_not(None)
            )
        ).all()
        bucket: dict[str, list[float]] = defaultdict(list)
        for sev, created, resolved in rows:
            mins = (resolved - created).total_seconds() / 60
            bucket[sev].append(mins)
        return {
            sev: round(sum(v) / len(v), 1) if v else None
            for sev, v in bucket.items()
        }
