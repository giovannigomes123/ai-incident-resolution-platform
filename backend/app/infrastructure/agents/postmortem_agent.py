from pydantic import Field

from app.infrastructure.agents.base import Agent, AgentOutput
from app.infrastructure.agents.diagnostics_agent import DiagnosticsOutput
from app.infrastructure.agents.resolution_agent import ResolutionOutput
from app.infrastructure.llm.prompts import POSTMORTEM_SYSTEM


class ActionItem(AgentOutput):
    description: str
    owner: str = "on-call"
    due: str = "next sprint"


class PostmortemOutput(AgentOutput):
    title: str
    impact: str = ""
    detection: str = ""
    response: str = ""
    root_cause: str = ""
    lessons_learned: list[str] = Field(default_factory=list)
    action_items: list[ActionItem] = Field(default_factory=list)
    markdown: str = ""


class PostmortemAgent(Agent):
    name = "postmortem"
    system_prompt = POSTMORTEM_SYSTEM
    output_schema = PostmortemOutput

    def run(
        self,
        *,
        title: str,
        description: str,
        severity: str,
        category: str,
        diagnostics: DiagnosticsOutput,
        resolution: ResolutionOutput,
    ) -> PostmortemOutput:
        fixes_txt = "\n".join(
            f"  {f.order}. [{f.kind}] {f.title} — owner={f.owner}, ~{f.estimate_minutes}min, risk={f.risk}"
            for f in resolution.fixes
        ) or "(none)"
        timeline_txt = "\n".join(
            f"  {t.t} — {t.event}" for t in diagnostics.timeline
        ) or "(none)"
        user = (
            f"Incident: {title}\n"
            f"Severity: {severity} | Category: {category}\n\n"
            f"Description:\n{description}\n\n"
            f"Diagnosis:\n"
            f"  Root cause: {diagnostics.root_cause}\n"
            f"  Confidence: {diagnostics.confidence:.2f}\n"
            f"  Summary: {diagnostics.summary}\n\n"
            f"Timeline:\n{timeline_txt}\n\n"
            f"Resolution applied:\n{fixes_txt}\n\n"
            f"Verification steps:\n"
            + "\n".join(f"  - {v}" for v in resolution.verification_steps)
            + "\n\nWrite the postmortem and return JSON."
        )
        data = self._ask(user, temperature=0.3)
        return PostmortemOutput.model_validate(data)
