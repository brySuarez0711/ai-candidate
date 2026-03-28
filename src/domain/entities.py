from __future__ import annotations

from dataclasses import field

from pydantic.dataclasses import dataclass

from src.domain.value_objects import CompatibilityScore, Recommendation


@dataclass(frozen=True)
class JobDescription:
    title: str
    description: str
    requirements: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class CandidateProfile:
    name: str
    experience: str
    skills: list[str] = field(default_factory=list)
    education: str = ""
    notes: str = ""


@dataclass(frozen=True)
class ScreeningResult:
    score: CompatibilityScore
    strengths: list[str]
    gaps: list[str]
    recommendation: Recommendation
    summary: str
