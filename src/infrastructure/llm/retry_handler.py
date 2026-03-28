from __future__ import annotations

import logging
import time
from typing import Callable, TypeVar

from src.domain.exceptions import LLMConnectionError

logger = logging.getLogger(__name__)

T = TypeVar("T")


def with_retries(
    fn: Callable[[], T],
    max_retries: int = 3,
    base_delay: float = 1.0,
) -> T:
    last_exc: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            return fn()
        except Exception as exc:
            last_exc = exc
            if attempt == max_retries:
                break
            delay = base_delay * (2 ** (attempt - 1))
            logger.warning(
                "Attempt %d/%d failed (%s). Retrying in %.1fs…",
                attempt,
                max_retries,
                exc,
                delay,
            )
            time.sleep(delay)

    raise LLMConnectionError(
        f"All {max_retries} attempts failed. Last error: {last_exc}"
    ) from last_exc
