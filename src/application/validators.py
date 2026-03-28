from __future__ import annotations

from src.application.dtos import ScreeningRequest
from src.domain.exceptions import InvalidInputError

DEFAULT_MAX_LENGTH = 10_000


class InputValidator:
    def __init__(self, max_length: int = DEFAULT_MAX_LENGTH) -> None:
        self._max_length = max_length

    def validate(self, request: ScreeningRequest) -> None:
        self._validate_required_text(request.job_description, "job_description")
        self._validate_required_text(request.name, "name")
        self._validate_required_text(request.experience, "experience")
        self._validate_required_text(request.education, "education")
        self._validate_optional_text(request.notes, "notes")
        self._validate_skills(request.skills)

    def _validate_required_text(self, value: str, field: str) -> None:
        self._check_not_empty(value, field)
        self._check_max_length(value, field)
        self._check_valid_text(value, field)

    def _validate_optional_text(self, value: str, field: str) -> None:
        if not isinstance(value, str):
            raise InvalidInputError(f"{field} must be a string.")
        self._check_max_length(value, field)
        self._check_valid_text(value, field)

    def _validate_skills(self, skills: list[str]) -> None:
        if not skills:
            raise InvalidInputError("skills cannot be empty.")
        for i, item in enumerate(skills):
            field = f"skills[{i}]"
            self._check_not_empty(item, field)
            self._check_max_length(item, field)
            self._check_valid_text(item, field)

    def _check_not_empty(self, value: str, field: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise InvalidInputError(f"{field} cannot be empty.")

    def _check_max_length(self, value: str, field: str) -> None:
        if len(value) > self._max_length:
            raise InvalidInputError(
                f"{field} exceeds maximum length of {self._max_length} characters."
            )

    def _check_valid_text(self, value: str, field: str) -> None:
        if "\x00" in value:
            raise InvalidInputError(f"{field} contains invalid binary content.")
