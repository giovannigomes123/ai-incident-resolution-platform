"""Popula o banco e o Pinecone com 50 incidentes históricos.

- Insere direto via SQLAlchemy (não passa pelo LLM) para ser barato e rápido.
- Cria também análises e postmortems sintéticos baseados em `root_cause`.
- Embeddings de cada incidente vão para o Pinecone como memória do RAG.
"""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from uuid import uuid4

from sqlalchemy import select

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.logging import configure_logging, get_logger
from app.domain.value_objects import IncidentStatus
from app.infrastructure.database.models import (
    AnalysisModel,
    IncidentModel,
    PostmortemModel,
)
from app.infrastructure.llm.openai_client import get_openai_client
from app.infrastructure.vector.pinecone_client import get_vector_memory
from app.seeds.fixtures import IncidentFixture, get_fixtures

configure_logging()
logger = get_logger("seed")


def _synthetic_analysis(fix: IncidentFixture) -> dict:
    return {
        "root_cause": fix.root_cause,
        "confidence": round(random.uniform(0.7, 0.95), 2),
        "fixes": [
            {
                "order": 1,
                "kind": "mitigation",
                "title": "Mitigate immediate impact",
                "description": f"Apply temporary workaround addressing: {fix.root_cause[:80]}",
                "owner": "on-call",
                "estimate_minutes": random.choice([5, 10, 15, 20]),
                "risk": "low",
            },
            {
                "order": 2,
                "kind": "fix",
                "title": "Apply permanent fix",
                "description": f"Resolve the underlying issue: {fix.root_cause}",
                "owner": random.choice(["backend", "platform", "data"]),
                "estimate_minutes": random.choice([30, 60, 90, 120]),
                "risk": random.choice(["low", "medium"]),
            },
        ],
        "timeline": [
            {"t": "T-0", "event": "Alert fired"},
            {"t": "T+2m", "event": "On-call acknowledged"},
            {"t": "T+8m", "event": "Mitigation applied"},
            {"t": "T+25m", "event": "Permanent fix deployed"},
            {"t": "T+30m", "event": "Verified resolution"},
        ],
        "summary": f"{fix.title}. Root cause: {fix.root_cause}",
    }


def _synthetic_postmortem(fix: IncidentFixture, ana: dict) -> dict:
    md = f"""# Postmortem: {fix.title}

**Severity:** {fix.severity.value}
**Category:** {fix.category.value}

## Impact
Users affected by `{fix.category.value}` failures for a short period.

## Detection
Alerts via internal monitoring; reproduced in staging.

## Response
{ana['fixes'][0]['description']} followed by {ana['fixes'][1]['description']}.

## Root cause
{fix.root_cause}

## Lessons learned
- Improve monitoring coverage for {fix.category.value}-class incidents.
- Add automated check that would have caught the regression earlier.

## Action items
- [ ] Add regression test  — owner: backend, due: next sprint
- [ ] Update runbook — owner: on-call, due: this week
"""
    return {
        "title": f"Postmortem: {fix.title}",
        "markdown": md,
        "impact": "Brief customer impact, contained quickly.",
        "detection": "Alerted via internal monitoring.",
        "response": "Mitigation followed by permanent fix.",
        "root_cause": fix.root_cause,
        "lessons_learned": [
            "Better monitoring for the failure mode.",
            "Add automated regression test.",
        ],
        "action_items": [
            {"description": "Add regression test", "owner": "backend", "due": "next sprint"},
            {"description": "Update runbook", "owner": "on-call", "due": "this week"},
        ],
    }


def run() -> None:
    random.seed(42)
    fixtures = get_fixtures(limit=settings.SEED_COUNT)

    with SessionLocal() as session:
        existing = session.execute(select(IncidentModel).limit(1)).scalar_one_or_none()
        if existing is not None:
            logger.info("seed.skip", reason="incidents table already populated")
            return

        memory = get_vector_memory()
        openai = get_openai_client()

        # Embeddings em lote para minimizar custo
        texts = [f"{f.title}\n{f.description}" for f in fixtures]
        logger.info("seed.embedding", count=len(texts))
        embeddings = openai.embed_many(texts)

        vectors = []
        for fix, vec in zip(fixtures, embeddings, strict=True):
            now = datetime.utcnow() - timedelta(
                days=random.randint(1, 90), hours=random.randint(0, 23)
            )
            duration = timedelta(minutes=random.randint(15, 240))
            resolved = now + duration

            inc = IncidentModel(
                id=uuid4(),
                title=fix.title,
                description=fix.description,
                reporter=random.choice([
                    "alice@airp.dev", "bob@airp.dev", "carol@airp.dev", "dan@airp.dev"
                ]),
                severity=fix.severity.value,
                category=fix.category.value,
                status=IncidentStatus.RESOLVED.value,
                tags=list(fix.tags),
                incident_metadata={"seed": True},
                created_at=now,
                resolved_at=resolved,
            )
            session.add(inc)
            session.flush()

            ana_data = _synthetic_analysis(fix)
            session.add(AnalysisModel(
                id=uuid4(),
                incident_id=inc.id,
                root_cause=ana_data["root_cause"],
                confidence=ana_data["confidence"],
                fixes=ana_data["fixes"],
                timeline=ana_data["timeline"],
                similar=[],
                summary=ana_data["summary"],
            ))

            pm_data = _synthetic_postmortem(fix, ana_data)
            session.add(PostmortemModel(
                id=uuid4(),
                incident_id=inc.id,
                title=pm_data["title"],
                markdown=pm_data["markdown"],
                impact=pm_data["impact"],
                detection=pm_data["detection"],
                response=pm_data["response"],
                root_cause=pm_data["root_cause"],
                lessons_learned=pm_data["lessons_learned"],
                action_items=pm_data["action_items"],
            ))

            vectors.append((
                str(inc.id),
                vec,
                {
                    "title": fix.title,
                    "text": (fix.title + "\n" + fix.description)[:1500],
                    "severity": fix.severity.value,
                    "category": fix.category.value,
                    "root_cause": fix.root_cause,
                },
            ))

        session.commit()
        logger.info("seed.db_done", count=len(fixtures))

        # Push para o Pinecone em batches
        BATCH = 25
        for i in range(0, len(vectors), BATCH):
            memory.index.upsert(vectors=vectors[i : i + BATCH])
        logger.info("seed.pinecone_done", count=len(vectors))


if __name__ == "__main__":
    run()
