"""Base agent interface providing logging, error handling, validation, and LLM orchestration."""

import logging
from typing import Any, Dict, Generic, Optional, Type, TypeVar

from pydantic import BaseModel

from backend.services.llm_provider import LLMProviderService

InputT = TypeVar("InputT")
OutputT = TypeVar("OutputT", bound=BaseModel)


class BaseAgent(Generic[InputT, OutputT]):
    """Abstract base class for all specialized marketing intelligence agents."""

    name: str = "BaseAgent"
    responsibility: str = ""

    def __init__(self, llm_service: Optional[LLMProviderService] = None) -> None:
        self.llm = llm_service or LLMProviderService()
        self.logger = logging.getLogger(f"agents.{self.name}")

    def run_llm(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        schema_cls: Type[OutputT],
        user: Any = None,
    ) -> OutputT:
        self.logger.info("[%s] Executing structured LLM task", self.name)
        result = self.llm.generate_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            schema_cls=schema_cls,
            user=user,
        )
        self.logger.info("[%s] Completed structured output validation", self.name)
        return result

    @staticmethod
    def compact_json(data: Any, max_chars: int = 12000) -> str:
        import json

        text = json.dumps(data, ensure_ascii=False, default=str)
        if len(text) > max_chars:
            return text[:max_chars] + "... [truncated]"
        return text
