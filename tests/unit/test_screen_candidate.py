import json
from unittest.mock import MagicMock

import pytest

from src.application.dtos import ScreeningRequest
from src.application.screen_candidate import ScreenCandidateUseCase
from src.domain.entities import ScreeningResult
from src.domain.exceptions import InvalidInputError, InvalidLLMResponseError
from src.domain.ports import LLMPort
from src.domain.value_objects import CompatibilityScore, Recommendation
from src.infrastructure.llm.response_parser import parse_llm_response


def _mock_llm(result: ScreeningResult) -> LLMPort:
    mock = MagicMock(spec=LLMPort)
    mock.analyze.return_value = result
    return mock


def _default_result() -> ScreeningResult:
    return ScreeningResult(
        score=CompatibilityScore(value=78),
        strengths=["Python experience"],
        gaps=["No Kubernetes"],
        recommendation=Recommendation.REVIEW,
        summary="Decent candidate.",
    )


def _sample_request(**kwargs) -> ScreeningRequest:
    base = {
        "job_description": "Backend Engineer with Python",
        "name": "María Fernández",
        "experience": "5 years Python experience",
        "skills": ["Python", "FastAPI"],
        "education": "Computer Science — MIT",
        "notes": "Interested in ML.",
    }
    base.update(kwargs)
    return ScreeningRequest(**base)


class TestScreenCandidateUseCase:
    def test_successful_screening(self):
        llm = _mock_llm(_default_result())
        uc = ScreenCandidateUseCase(llm=llm)
        response = uc.execute(_sample_request())
        assert response.compatibility_score == 78
        assert response.recommendation == "review"
        assert "Python experience" in response.strengths
        llm.analyze.assert_called_once()

    def test_candidate_fields_passed_to_llm(self):
        llm = _mock_llm(_default_result())
        uc = ScreenCandidateUseCase(llm=llm)
        uc.execute(_sample_request())

        job, candidate = llm.analyze.call_args[0]
        assert job.title == ""
        assert job.requirements == []
        assert job.description == "Backend Engineer with Python"
        assert candidate.name == "María Fernández"
        assert candidate.skills == ["Python", "FastAPI"]
        assert candidate.education == "Computer Science — MIT"
        assert candidate.experience == "5 years Python experience"
        assert candidate.notes == "Interested in ML."

    def test_invalid_input_raises(self):
        llm = _mock_llm(_default_result())
        uc = ScreenCandidateUseCase(llm=llm)
        with pytest.raises(InvalidInputError):
            uc.execute(_sample_request(job_description=""))
        llm.analyze.assert_not_called()


class TestParseResponse:
    def test_valid_json_parsed(self):
        raw = json.dumps(
            {
                "compatibility_score": 85,
                "strengths": ["Java"],
                "gaps": [],
                "recommendation": "advance",
                "summary": "Great fit.",
            }
        )
        result = parse_llm_response(raw)
        assert result.score.value == 85
        assert result.recommendation is Recommendation.ADVANCE

    def test_invalid_json_raises(self):
        with pytest.raises(InvalidLLMResponseError, match="not valid JSON"):
            parse_llm_response("not json at all")

    def test_missing_fields_raises(self):
        raw = json.dumps({"compatibility_score": 50})
        with pytest.raises(InvalidLLMResponseError, match="Missing fields"):
            parse_llm_response(raw)

    def test_invalid_recommendation_raises(self):
        raw = json.dumps(
            {
                "compatibility_score": 50,
                "strengths": [],
                "gaps": [],
                "recommendation": "maybe",
                "summary": "...",
            }
        )
        with pytest.raises(InvalidLLMResponseError, match="Invalid recommendation"):
            parse_llm_response(raw)
