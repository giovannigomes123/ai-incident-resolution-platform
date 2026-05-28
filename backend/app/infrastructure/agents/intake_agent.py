from pydantic import Field

from app.domain.value_objects import Category, Severity
from app.infrastructure.agents.base import Agent, AgentOutput
from app.infrastructure.llm.prompts import INTAKE_SYSTEM


class IntakeOutput(AgentOutput):
    title: str
    category: Category = Category.OTHER
    severity: Severity = Severity.SEV3
    tags: list[str] = Field(default_factory=list)
    normalized_description: str = ""
    affected_systems: list[str] = Field(default_factory=list)


class IntakeAgent(Agent):
    name = "intake"
    system_prompt = INTAKE_SYSTEM
    output_schema = IntakeOutput

    def run(self, *, raw_title: str, raw_description: str, reporter: str) -> IntakeOutput:
        user = (
            f"Reporter: {reporter}\n"
            f"Title (raw): {raw_title}\n"
            f"Description (raw):\n{raw_description}\n\n"
            "Return the intake JSON."
        )
        data = self._ask(user, temperature=0.1)
        return IntakeOutput.model_validate(data)
