from __future__ import annotations

import logging

import openai

from src.domain.entities import CandidateProfile, JobDescription, ScreeningResult
from src.domain.exceptions import LLMConnectionError
from src.domain.ports import LLMPort
from src.infrastructure.config import settings
from src.infrastructure.llm.prompt_templates import SYSTEM_PROMPT, build_messages
from src.infrastructure.llm.response_parser import parse_llm_response
from src.infrastructure.llm.retry_handler import with_retries
from src.infrastructure.logging.llm_logger import LLMCallLogger, LLMCallRecord, Timer

logger = logging.getLogger(__name__)


class OpenAIAdapter(LLMPort):
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        timeout: int | None = None,
        max_retries: int | None = None,
    ) -> None:
        self._api_key = api_key or settings.OPENAI_API_KEY
        self._model = model or settings.OPENAI_MODEL
        self._timeout = timeout or settings.OPENAI_TIMEOUT
        self._max_retries = max_retries or settings.OPENAI_MAX_RETRIES
        self._client = openai.OpenAI(
            api_key=self._api_key,
            timeout=self._timeout,
        )

    def analyze(self, job: JobDescription, candidate: CandidateProfile) -> ScreeningResult:
        user_messages = build_messages(job, candidate)
        oai_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + user_messages

        def _call() -> ScreeningResult:
            timer = Timer()
            try:
                with timer:
                    response = self._client.chat.completions.create(
                        model=self._model,
                        messages=oai_messages,
                    )
                raw = response.choices[0].message.content
                LLMCallLogger.log(
                    LLMCallRecord(
                        model=self._model,
                        input_tokens=response.usage.prompt_tokens,
                        output_tokens=response.usage.completion_tokens,
                        elapsed_seconds=timer.elapsed,
                        success=True,
                    )
                )
                return parse_llm_response(raw)
            except openai.APIConnectionError as exc:
                raise LLMConnectionError(str(exc)) from exc
            except openai.RateLimitError as exc:
                raise LLMConnectionError(f"Rate limited: {exc}") from exc
            except openai.APIStatusError as exc:
                raise LLMConnectionError(f"API error {exc.status_code}: {exc}") from exc

        return with_retries(_call, max_retries=self._max_retries)
