from __future__ import annotations

from enum import Enum

from pydantic import Field, field_validator
from pydantic.dataclasses import dataclass


class Recommendation(str, Enum):
    ADVANCE = "advance"
    REVIEW = "review"
    REJECT = "reject"


@dataclass(frozen=True)
class CompatibilityScore:
    value: int = Field(ge=0, le=100)

    @field_validator("value")
    @classmethod
    def _check_range(cls, v: int) -> int:
        if not (0 <= v <= 100):
            raise ValueError(f"Score must be between 0 and 100, got {v}")
        return v
