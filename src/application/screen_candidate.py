from __future__ import annotations

from src.application.dtos import ScreeningRequest, ScreeningResponse
from src.application.validators import InputValidator
from src.domain.entities import CandidateProfile, JobDescription
from src.domain.ports import LLMPort, ScreenerPort


class ScreenCandidateUseCase(ScreenerPort):
    def __init__(self, llm: LLMPort, validator: InputValidator | None = None) -> None:
        self._llm = llm
        self._validator = validator or InputValidator()

    def execute(self, request: ScreeningRequest) -> ScreeningResponse:
        self._validator.validate(request)

        job = JobDescription(
            title="",
            description=request.job_description.strip(),
            requirements=[],
        )
        candidate = CandidateProfile(
            name=request.name.strip(),
            experience=request.experience.strip(),
            skills=list(request.skills),
            education=request.education.strip(),
            notes=request.notes.strip(),
        )

        result = self.screen(job, candidate)

        return ScreeningResponse(
            compatibility_score=result.score.value,
            strengths=result.strengths,
            gaps=result.gaps,
            recommendation=result.recommendation.value,
            summary=result.summary,
        )

    def screen(self, job: JobDescription, candidate: CandidateProfile):
        return self._llm.analyze(job, candidate)
