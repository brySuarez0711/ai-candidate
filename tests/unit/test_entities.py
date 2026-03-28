import pytest
from pydantic import ValidationError

from src.domain.entities import CandidateProfile, JobDescription, ScreeningResult
from src.domain.value_objects import CompatibilityScore, Recommendation


class TestCompatibilityScore:
    def test_valid_scores(self):
        assert CompatibilityScore(value=0).value == 0
        assert CompatibilityScore(value=50).value == 50
        assert CompatibilityScore(value=100).value == 100

    def test_score_below_zero_raises(self):
        with pytest.raises(ValidationError):
            CompatibilityScore(value=-1)

    def test_score_above_100_raises(self):
        with pytest.raises(ValidationError):
            CompatibilityScore(value=101)


class TestRecommendation:
    def test_valid_values(self):
        assert Recommendation("advance") is Recommendation.ADVANCE
        assert Recommendation("review") is Recommendation.REVIEW
        assert Recommendation("reject") is Recommendation.REJECT

    def test_invalid_value_raises(self):
        with pytest.raises(ValueError):
            Recommendation("maybe")


class TestJobDescription:
    def test_creation(self):
        job = JobDescription(title="Dev", description="Build stuff", requirements=["Python"])
        assert job.title == "Dev"
        assert job.requirements == ["Python"]


class TestCandidateProfile:
    def test_creation(self):
        c = CandidateProfile(name="Ana", experience="5 years", skills=["Python", "AWS"])
        assert c.name == "Ana"
        assert "Python" in c.skills


class TestScreeningResult:
    def test_creation(self):
        result = ScreeningResult(
            score=CompatibilityScore(value=78),
            strengths=["Python"],
            gaps=["Kubernetes"],
            recommendation=Recommendation.REVIEW,
            summary="Good fit overall.",
        )
        assert result.score.value == 78
        assert result.recommendation is Recommendation.REVIEW
