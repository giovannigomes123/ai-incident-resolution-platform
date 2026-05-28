from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel

from app.core.logging import get_logger
from app.infrastructure.llm.openai_client import OpenAIClient

logger = get_logger(__name__)


class AgentOutput(BaseModel):
    """Base para outputs estruturados de agentes."""

    model_config = {"extra": "ignore"}


class Agent(ABC):
    """Contrato base de um agente. Cada subclasse implementa `run`."""

    name: str = "agent"
    system_prompt: str = ""
    output_schema: type[AgentOutput]

    def __init__(self, llm: OpenAIClient) -> None:
        self.llm = llm

    def _ask(self, user: str, *, temperature: float | None = None) -> dict[str, Any]:
        logger.info("agent.run", agent=self.name)
        return self.llm.complete_json(
            system=self.system_prompt,
            user=user,
            temperature=temperature,
        )

    @abstractmethod
    def run(self, *args: Any, **kwargs: Any) -> AgentOutput:  # pragma: no cover
        ...
