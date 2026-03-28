from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from src.application.dtos import ScreeningResponse
from src.domain.exceptions import InvalidInputError, LLMConnectionError
from src.infrastructure.job_description import JobDescriptionConfig
from src.interface.api import app

client = TestClient(app)

_API_SETTINGS = SimpleNamespace(
    MAX_INPUT_LENGTH=10000,
)


def _mock_response() -> ScreeningResponse:
    return ScreeningResponse(
        compatibility_score=85,
        strengths=["Strong Python", "AWS experience"],
        gaps=["No leadership"],
        recommendation="advance",
        summary="Excellent candidate.",
    )


def _screen_json(**extra):
    body = {
        "name": "María Fernández",
        "experience": "5 years backend",
        "skills": "Python, FastAPI",
        "education": "BS CS",
        "notes": "No K8s yet.",
    }
    body.update(extra)
    return body


@pytest.fixture(autouse=True)
def api_settings(monkeypatch):
    monkeypatch.setattr("src.interface.api.settings", _API_SETTINGS)


class TestScreenEndpoint:
    @patch("src.interface.api.OpenAIAdapter")
    def test_screen_success(self, mock_adapter_cls):
        mock_adapter_cls.return_value = MagicMock()

        with patch("src.interface.api.ScreenCandidateUseCase") as mock_use_case_cls:
            mock_use_case = MagicMock()
            mock_use_case.execute.return_value = _mock_response()
            mock_use_case_cls.return_value = mock_use_case

            resp = client.post("/screen", json=_screen_json())

        assert resp.status_code == 200
        data = resp.json()
        assert data["compatibility_score"] == 85
        assert data["recommendation"] == "advance"
        assert "Strong Python" in data["strengths"]

        call_args = mock_use_case.execute.call_args[0][0]
        assert call_args.job_description == JobDescriptionConfig.get()
        assert call_args.name == "María Fernández"
        assert call_args.skills == ["Python", "FastAPI"]
        assert call_args.notes == "No K8s yet."

    @patch("src.interface.api.OpenAIAdapter")
    def test_screen_skills_as_list(self, mock_adapter_cls):
        mock_adapter_cls.return_value = MagicMock()

        with patch("src.interface.api.ScreenCandidateUseCase") as mock_use_case_cls:
            mock_use_case = MagicMock()
            mock_use_case.execute.return_value = _mock_response()
            mock_use_case_cls.return_value = mock_use_case

            resp = client.post(
                "/screen",
                json=_screen_json(skills=["Python", "Docker"]),
            )

        assert resp.status_code == 200
        call_args = mock_use_case.execute.call_args[0][0]
        assert call_args.skills == ["Python", "Docker"]

    def test_screen_always_has_job_description(self):
        """Job description is now hardcoded, so the endpoint always works."""
        assert JobDescriptionConfig.get() != ""

    def test_screen_invalid_input_empty_name(self):
        resp = client.post("/screen", json=_screen_json(name=""))
        assert resp.status_code == 422

    @patch("src.interface.api.OpenAIAdapter")
    def test_screen_llm_error(self, mock_adapter_cls):
        mock_adapter_cls.return_value = MagicMock()

        with patch("src.interface.api.ScreenCandidateUseCase") as mock_use_case_cls:
            mock_use_case = MagicMock()
            mock_use_case.execute.side_effect = LLMConnectionError("Connection failed")
            mock_use_case_cls.return_value = mock_use_case

            resp = client.post("/screen", json=_screen_json())

        assert resp.status_code == 502
        assert "Connection failed" in resp.json()["detail"]

    @patch("src.interface.api.OpenAIAdapter")
    def test_screen_domain_error(self, mock_adapter_cls):
        mock_adapter_cls.return_value = MagicMock()

        with patch("src.interface.api.ScreenCandidateUseCase") as mock_use_case_cls:
            mock_use_case = MagicMock()
            mock_use_case.execute.side_effect = InvalidInputError("Bad input")
            mock_use_case_cls.return_value = mock_use_case

            resp = client.post("/screen", json=_screen_json())

        assert resp.status_code == 422
        assert "Bad input" in resp.json()["detail"]


class TestHealthEndpoint:
    def test_health(self):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}
