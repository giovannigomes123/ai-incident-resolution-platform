from typing import Literal

from pydantic import Field

from app.infrastructure.agents.base import Agent, AgentOutput
from app.infrastructure.llm.prompts import RESOLUTION_SYSTEM


class FixStep(AgentOutput):
    order: int
    kind: Literal["mitigation", "fix"] = "fix"
    title: str
    description: str
    owner: str = "on-call"
    estimate_minutes: int = 15
    risk: Literal["low", "medium", "high"] = "low"


class ResolutionOutput(AgentOutput):
    fixes: list[FixStep] = Field(default_factory=list)
    rollback_plan: str = ""
    verification_steps: list[str] = Field(default_factory=list)


class ResolutionAgent(Agent):
    name = "resolution"
    system_prompt = RESOLUTION_SYSTEM
    output_schema = ResolutionOutput

    def run(
        self,
        *,
        title: str,
        description: str,
        category: str,
        severity: str,
        root_cause: str,
        evidence: list[str],
    ) -> ResolutionOutput:
        ev = "\n".join(f"- {e}" for e in evidence) or "(none)"
        user = (
            f"Incident: {title}\n"
            f"Category: {category} | Severity: {severity}\n\n"
            f"Description:\n{description}\n\n"
            f"Diagnosed root cause:\n{root_cause}\n\n"
            f"Evidence:\n{ev}\n\n"
            "Build the resolution plan and return JSON."
        )
        data = self._ask(user)
        return ResolutionOutput.model_validate(data)
