from __future__ import annotations

import json

from src.domain.entities import ScreeningResult
from src.domain.exceptions import InvalidLLMResponseError
from src.domain.value_objects import CompatibilityScore, Recommendation


def parse_llm_response(raw: str) -> ScreeningResult:
    """Parse raw LLM JSON text into a ScreeningResult."""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise InvalidLLMResponseError(f"Response is not valid JSON: {exc}") from exc

    required = {"compatibility_score", "strengths", "gaps", "recommendation", "summary"}
    missing = required - set(data.keys())
    if missing:
        raise InvalidLLMResponseError(f"Missing fields in LLM response: {missing}")

    try:
        recommendation = Recommendation(data["recommendation"])
    except ValueError as exc:
        raise InvalidLLMResponseError(
            f"Invalid recommendation value: {data['recommendation']}"
        ) from exc

    return ScreeningResult(
        score=CompatibilityScore(value=data["compatibility_score"]),
        strengths=data["strengths"],
        gaps=data["gaps"],
        recommendation=recommendation,
        summary=data["summary"],
    )
