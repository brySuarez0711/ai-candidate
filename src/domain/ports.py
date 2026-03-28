from __future__ import annotations

from abc import ABC, abstractmethod

from src.domain.entities import CandidateProfile, JobDescription, ScreeningResult


class LLMPort(ABC):
    @abstractmethod
    def analyze(self, job: JobDescription, candidate: CandidateProfile) -> ScreeningResult:
        """Send job and candidate data to the LLM and return a screening result."""


class ScreenerPort(ABC):
    @abstractmethod
    def screen(self, job: JobDescription, candidate: CandidateProfile) -> ScreeningResult:
        """Execute the full screening use case."""
