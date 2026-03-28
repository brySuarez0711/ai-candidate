import pytest

from src.application.dtos import ScreeningRequest
from src.application.validators import InputValidator
from src.domain.exceptions import InvalidInputError


def _request(**overrides) -> ScreeningRequest:
    base = {
        "job_description": "Senior Python Dev needed",
        "name": "Alice",
        "experience": "5 years in Python",
        "skills": ["Python", "Django"],
        "education": "BS Computer Science",
        "notes": "",
    }
    base.update(overrides)
    return ScreeningRequest(**base)


@pytest.fixture
def validator():
    return InputValidator(max_length=100)


class TestInputValidator:
    def test_valid_request_passes(self, validator):
        validator.validate(_request())

    def test_empty_job_raises(self, validator):
        with pytest.raises(InvalidInputError, match="job_description"):
            validator.validate(_request(job_description=""))

    def test_whitespace_only_job_raises(self, validator):
        with pytest.raises(InvalidInputError, match="job_description"):
            validator.validate(_request(job_description="   "))

    def test_empty_name_raises(self, validator):
        with pytest.raises(InvalidInputError, match="name"):
            validator.validate(_request(name=""))

    def test_empty_experience_raises(self, validator):
        with pytest.raises(InvalidInputError, match="experience"):
            validator.validate(_request(experience="  "))

    def test_empty_education_raises(self, validator):
        with pytest.raises(InvalidInputError, match="education"):
            validator.validate(_request(education=""))

    def test_empty_skills_list_raises(self, validator):
        with pytest.raises(InvalidInputError, match="skills cannot be empty"):
            validator.validate(_request(skills=[]))

    def test_notes_may_be_empty(self, validator):
        validator.validate(_request(notes=""))

    def test_job_exceeds_max_length(self, validator):
        with pytest.raises(InvalidInputError, match="maximum length"):
            validator.validate(_request(job_description="x" * 101))

    def test_experience_exceeds_max_length(self, validator):
        with pytest.raises(InvalidInputError, match="maximum length"):
            validator.validate(_request(experience="x" * 101))

    def test_binary_content_in_job_raises(self, validator):
        with pytest.raises(InvalidInputError, match="binary"):
            validator.validate(_request(job_description="hello\x00world"))

    def test_binary_content_in_notes_raises(self, validator):
        with pytest.raises(InvalidInputError, match="binary"):
            validator.validate(_request(notes="hello\x00world"))
