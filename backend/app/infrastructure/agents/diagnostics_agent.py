from typing import Any

from pydantic import Field, field_validator

from app.infrastructure.agents.base import Agent, AgentOutput
from app.infrastructure.agents.memory_agent import SimilarHit
from app.infrastructure.llm.prompts import DIAGNOSTICS_SYSTEM


class TimelineEntry(AgentOutput):
    t: str
    event: str


class DiagnosticsOutput(AgentOutput):
    root_cause: str
    confidence: float = 0.0
    reasoning: str = ""
    evidence: list[str] = Field(default_factory=list)
    timeline: list[TimelineEntry] = Field(default_factory=list)
    summary: str = ""

    @field_validator("confidence")
    @classmethod
    def clamp(cls, v: float) -> float:
        return max(0.0, min(1.0, float(v)))


class DiagnosticsAgent(Agent):
    name = "diagnostics"
    system_prompt = DIAGNOSTICS_SYSTEM
    output_schema = DiagnosticsOutput

    def run(
        self,
        *,
        title: str,
        description: str,
        category: str,
        severity: str,
        similar: list[SimilarHit],
    ) -> DiagnosticsOutput:
        ctx = self._format_context(similar)
        user = (
            f"Current incident\n"
            f"================\n"
            f"Title: {title}\n"
            f"Category: {category}\n"
            f"Severity: {severity}\n"
            f"Description:\n{description}\n\n"
            f"Historical context (RAG, top {len(similar)})\n"
            f"================\n"
            f"{ctx if ctx else '(no similar incidents found)'}\n\n"
            "Diagnose the root cause and return the JSON."
        )
        data = self._ask(user)
        return DiagnosticsOutput.model_validate(data)

    @staticmethod
    def _format_context(similar: list[SimilarHit]) -> str:
        lines: list[str] = []
        for s in similar:
            block: list[str] = [
                f"[{str(s.incident_id)[:8]}] {s.title} (score={s.score:.2f})",
            ]
            if s.category:
                block.append(f"  category: {s.category}")
            if s.severity:
                block.append(f"  severity: {s.severity}")
            if s.root_cause:
                block.append(f"  past root cause: {s.root_cause}")
            block.append(f"  summary: {s.summary}")
            lines.append("\n".join(block))
        return "\n\n".join(lines)
