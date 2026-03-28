import json
from unittest.mock import MagicMock, patch

import pytest

from src.domain.entities import CandidateProfile, JobDescription
from src.domain.exceptions import LLMConnectionError
from src.domain.value_objects import Recommendation
from src.infrastructure.llm.openai_adapter import OpenAIAdapter


def _valid_llm_json() -> str:
    return json.dumps(
        {
            "compatibility_score": 72,
            "strengths": ["Strong Python"],
            "gaps": ["No cloud experience"],
            "recommendation": "review",
            "summary": "Promising but needs cloud skills.",
        }
    )


@pytest.fixture
def adapter():
    with patch("src.infrastructure.llm.openai_adapter.openai") as mock_mod:
        a = OpenAIAdapter(api_key="test-key", max_retries=1)

        mock_response = MagicMock()
        mock_response.choices = [MagicMock(message=MagicMock(content=_valid_llm_json()))]
        mock_response.usage.prompt_tokens = 500
        mock_response.usage.completion_tokens = 200

        a._client.chat.completions.create = MagicMock(return_value=mock_response)
        yield a


class TestOpenAIAdapterIntegration:
    def test_analyze_returns_screening_result(self, adapter):
        job = JobDescription(title="Dev", description="Python dev", requirements=["Python"])
        candidate = CandidateProfile(name="Ana", experience="4 years", skills=["Python"])

        result = adapter.analyze(job, candidate)

        assert result.score.value == 72
        assert result.recommendation is Recommendation.REVIEW
        assert "Strong Python" in result.strengths
        adapter._client.chat.completions.create.assert_called_once()

    def test_analyze_passes_system_prompt_in_messages(self, adapter):
        job = JobDescription(title="Dev", description="Python dev", requirements=["Python"])
        candidate = CandidateProfile(name="Ana", experience="4 years", skills=["Python"])

        adapter.analyze(job, candidate)

        call_kwargs = adapter._client.chat.completions.create.call_args
        messages = call_kwargs.kwargs.get("messages") or call_kwargs[1].get("messages")
        assert messages[0]["role"] == "system"

    def test_analyze_raises_on_connection_error(self):
        with patch("src.infrastructure.llm.openai_adapter.openai"):
            import openai as real_openai

            a = OpenAIAdapter(api_key="test-key", max_retries=1)
            a._client.chat.completions.create = MagicMock(
                side_effect=real_openai.APIConnectionError(request=MagicMock())
            )

            job = JobDescription(title="Dev", description="Python dev", requirements=["Python"])
            candidate = CandidateProfile(name="Ana", experience="4 years", skills=["Python"])

            with pytest.raises(LLMConnectionError):
                a.analyze(job, candidate)
