"""Agent 12: Final Report Generation Agent (synthesizes executive brief for PDF export)."""

from typing import Any, Dict

from backend.agents.base import BaseAgent
from backend.schemas.operations import FinalReportExecutiveOutput


class FinalReportGenerationAgent(BaseAgent):
    name = "FinalReportGenerationAgent"
    responsibility = (
        "Synthesize an executive summary, 30-day top priorities, and final actionable recommendations for downloadable reports."
    )

    def execute(
        self,
        *,
        full_dossier: Dict[str, Any],
        user: Any = None,
    ) -> FinalReportExecutiveOutput:
        system_prompt = (
            "You are a Managing Partner at a Digital Strategy Consultancy. Synthesize the complete marketing dossier "
            "into a crisp, executive-ready summary, top 30-day execution priorities, and final actionable recommendations."
        )
        user_prompt = (
            f"Complete Business & Marketing Dossier:\n{self.compact_json(full_dossier, 11000)}"
        )
        return self.run_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema_cls=FinalReportExecutiveOutput,
            user=user,
        )
