
"""
DataMind - LLM Provider

Provider abstraction for interacting with LLM APIs.
Initial provider: GroqCloud (OpenAI-compatible API).
"""

import os
import time
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


@dataclass
class LLMResponse:
    """Standardized response returned by an LLM provider."""

    content: str
    model: str
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    finish_reason: Optional[str] = None
    response_id: Optional[str] = None
    duration_seconds: Optional[float] = None


class LLMProvider:
    """Handles communication with a configured LLM provider."""

    def __init__(self):

        self.provider = os.getenv("LLM_PROVIDER", "groq").lower()
        self.api_key = os.getenv("LLM_API_KEY")
        self.base_url = os.getenv("LLM_BASE_URL")
        self.model = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")

        self.temperature = float(os.getenv("LLM_TEMPERATURE", "0"))
        self.max_tokens = int(os.getenv("LLM_MAX_TOKENS", "4096"))
        self.timeout = int(os.getenv("LLM_TIMEOUT", "60"))

        if not self.api_key:
            raise ValueError("LLM_API_KEY is missing from the environment.")

        if not self.base_url:
            raise ValueError("LLM_BASE_URL is missing from the environment.")

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout,
            max_retries=2
        )

    def generate(self, messages: list[dict[str, str]]) -> LLMResponse:
        """Sends messages to the configured LLM."""

        start_time = time.perf_counter()

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,  # type: ignore
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            duration = time.perf_counter() - start_time

            if not response.choices:
                raise RuntimeError("The LLM returned no choices.")

            choice = response.choices[0]
            content = choice.message.content or ""
            usage = response.usage

            # Preserve empty responses for diagnostic purposes.
            return LLMResponse(
                content=content.strip(),
                model=response.model or self.model,
                prompt_tokens=(
                    usage.prompt_tokens if usage else None
                ),
                completion_tokens=(
                    usage.completion_tokens if usage else None
                ),
                total_tokens=(
                    usage.total_tokens if usage else None
                ),
                finish_reason=choice.finish_reason,
                response_id=response.id,
                duration_seconds=round(duration, 3)
            )

        except Exception as error:
            raise RuntimeError(
                f"LLM provider error ({self.provider}): {error}"
            ) from error

    def test_connection(self) -> bool:
        """Performs a minimal request to verify API connectivity."""

        response = self.generate([
            {
                "role": "user",
                "content": "Respond with exactly: CONNECTION_OK"
            }
        ])

        return "CONNECTION_OK" in response.content.upper()
