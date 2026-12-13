"""Unified multi-provider LLM client (Gemini primary, Claude & OpenAI configurable) with LangChain Core orchestration."""

import json
import logging
import re
from dataclasses import dataclass
from typing import Optional, Type, TypeVar

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, ValidationError

from backend.core.config import get_settings
from backend.core.crypto import decrypt_secret

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class MissingAIKeyError(RuntimeError):
    """Raised when the active AI provider lacks a configured API key."""

    def __init__(self, provider: str, message: str) -> None:
        super().__init__(message)
        self.provider = provider


class AIExecutionError(RuntimeError):
    """Raised when an AI provider call fails or returns invalid structured output."""


@dataclass
class ProviderResolution:
    provider: str
    model: str
    api_key: str


class LLMProviderService:
    """Handles structured JSON generation via Gemini (primary), Claude, or OpenAI."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def resolve_provider(self, user=None) -> ProviderResolution:
        provider = (
            getattr(user, "preferred_ai_provider", None)
            or self.settings.DEFAULT_AI_PROVIDER
            or "gemini"
        ).lower()

        user_model = getattr(user, "preferred_model", None) or ""

        if provider == "gemini":
            user_key = decrypt_secret(getattr(user, "encrypted_gemini_key", "") or "")
            api_key = user_key or self.settings.GEMINI_API_KEY
            model = user_model or self.settings.GEMINI_MODEL
            if not api_key:
                raise MissingAIKeyError(
                    "gemini",
                    "Gemini API key is not configured. Set GEMINI_API_KEY in .env or add your key in User Settings.",
                )
            return ProviderResolution("gemini", model, api_key)

        if provider == "anthropic":
            user_key = decrypt_secret(getattr(user, "encrypted_anthropic_key", "") or "")
            api_key = user_key or self.settings.ANTHROPIC_API_KEY
            model = user_model or self.settings.ANTHROPIC_MODEL
            if not api_key:
                raise MissingAIKeyError(
                    "anthropic",
                    "Anthropic API key is not configured. Set ANTHROPIC_API_KEY in .env or add your key in User Settings.",
                )
            return ProviderResolution("anthropic", model, api_key)

        if provider == "openai":
            user_key = decrypt_secret(getattr(user, "encrypted_openai_key", "") or "")
            api_key = user_key or self.settings.OPENAI_API_KEY
            model = user_model or self.settings.OPENAI_MODEL
            if not api_key:
                raise MissingAIKeyError(
                    "openai",
                    "OpenAI API key is not configured. Set OPENAI_API_KEY in .env or add your key in User Settings.",
                )
            return ProviderResolution("openai", model, api_key)

        raise AIExecutionError(f"Unsupported AI provider '{provider}'.")

    @staticmethod
    def _extract_json_block(raw_text: str) -> str:
        cleaned = raw_text.strip()
        fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, flags=re.IGNORECASE)
        if fence_match:
            return fence_match.group(1).strip()
        start_obj = cleaned.find("{")
        end_obj = cleaned.rfind("}")
        if start_obj != -1 and end_obj != -1 and end_obj > start_obj:
            return cleaned[start_obj : end_obj + 1]
        return cleaned

    def _call_gemini(
        self,
        api_key: str,
        model: str,
        system_prompt: str,
        user_prompt: str,
        schema_cls: Type[T],
    ) -> str:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.35,
            response_mime_type="application/json",
            response_json_schema=schema_cls.model_json_schema(),
        )
        response = client.models.generate_content(
            model=model,
            contents=user_prompt,
            config=config,
        )
        return response.text or ""

    def _call_anthropic(
        self,
        api_key: str,
        model: str,
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        from anthropic import Anthropic

        client = Anthropic(api_key=api_key)
        msg = client.messages.create(
            model=model,
            max_tokens=4096,
            temperature=0.35,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        blocks = [b.text for b in msg.content if getattr(b, "type", "") == "text"]
        return "\n".join(blocks)

    def _call_openai(
        self,
        api_key: str,
        model: str,
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        completion = client.chat.completions.create(
            model=model,
            temperature=0.35,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return completion.choices[0].message.content or ""

    def generate_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        schema_cls: Type[T],
        user=None,
    ) -> T:
        """
        Orchestrate prompt formatting via LangChain Core and parse structured JSON
        into the target Pydantic schema.
        """
        resolved = self.resolve_provider(user)
        schema_json = json.dumps(schema_cls.model_json_schema(), indent=2)

        prompt_template = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "{system_prompt}\n\n"
                    "CRITICAL OUTPUT RULES:\n"
                    "1. Return ONLY valid JSON matching the exact schema below.\n"
                    "2. Never fabricate verifiable facts (like unverified prices, phone numbers, or live search volumes).\n"
                    "3. Clearly distinguish observed facts from AI estimates/assumptions.\n"
                    "4. Never copy competitor marketing text verbatim.\n\n"
                    "JSON SCHEMA:\n{schema_json}",
                ),
                ("human", "{user_prompt}"),
            ]
        )
        formatted = prompt_template.format_messages(
            system_prompt=system_prompt,
            schema_json=schema_json,
            user_prompt=user_prompt,
        )
        sys_msg = str(formatted[0].content)
        human_msg = str(formatted[1].content)

        raw_output = ""
        last_error: Optional[Exception] = None
        for attempt in range(2):
            try:
                if resolved.provider == "gemini":
                    raw_output = self._call_gemini(
                        resolved.api_key, resolved.model, sys_msg, human_msg, schema_cls
                    )
                elif resolved.provider == "anthropic":
                    raw_output = self._call_anthropic(
                        resolved.api_key, resolved.model, sys_msg, human_msg
                    )
                elif resolved.provider == "openai":
                    raw_output = self._call_openai(
                        resolved.api_key, resolved.model, sys_msg, human_msg
                    )

                json_str = self._extract_json_block(raw_output)
                return schema_cls.model_validate_json(json_str)
            except (ValidationError, json.JSONDecodeError) as exc:
                last_error = exc
                logger.warning(
                    "Structured output validation failed (attempt %d) on %s/%s: %s",
                    attempt + 1,
                    resolved.provider,
                    resolved.model,
                    exc,
                )
                human_msg = (
                    f"{user_prompt}\n\nPrevious response failed JSON schema validation with error: {exc}. "
                    "Return strictly valid JSON conforming to the schema."
                )
            except MissingAIKeyError:
                raise
            except Exception as exc:
                raise AIExecutionError(
                    f"AI provider '{resolved.provider}' ({resolved.model}) request failed: {exc}"
                ) from exc

        raise AIExecutionError(
            f"AI provider '{resolved.provider}' returned invalid structured output: {last_error}"
        )
