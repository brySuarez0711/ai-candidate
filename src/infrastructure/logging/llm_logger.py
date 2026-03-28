from __future__ import annotations

import logging
import time
from dataclasses import dataclass

logger = logging.getLogger("llm_calls")


@dataclass
class LLMCallRecord:
    model: str
    input_tokens: int
    output_tokens: int
    elapsed_seconds: float
    success: bool
    error: str | None = None


class LLMCallLogger:
    @staticmethod
    def log(record: LLMCallRecord) -> None:
        msg = (
            f"model={record.model} "
            f"input_tokens={record.input_tokens} "
            f"output_tokens={record.output_tokens} "
            f"elapsed={record.elapsed_seconds:.2f}s "
            f"success={record.success}"
        )
        if record.error:
            msg += f" error={record.error}"
        if record.success:
            logger.info(msg)
        else:
            logger.error(msg)


class Timer:
    def __enter__(self) -> Timer:
        self._start = time.perf_counter()
        return self

    def __exit__(self, *_: object) -> None:
        self.elapsed = time.perf_counter() - self._start
