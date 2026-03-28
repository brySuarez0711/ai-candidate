from __future__ import annotations

from pydantic.dataclasses import dataclass


@dataclass(frozen=True)
class ScreeningRequest:
    job_description: str
    name: str
    experience: str
    skills: list[str]
    education: str
    notes: str = ""


@dataclass(frozen=True)
class ScreeningResponse:
    compatibility_score: int
    strengths: list[str]
    gaps: list[str]
    recommendation: str
    summary: str
