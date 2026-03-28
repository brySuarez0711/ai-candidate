from src.domain.entities import CandidateProfile, JobDescription
from src.infrastructure.llm.prompt_templates import build_messages, build_user_prompt


def _sample_job():
    return JobDescription(
        title="Backend Engineer",
        description="Build microservices",
        requirements=["Python", "Docker"],
    )


def _sample_candidate():
    return CandidateProfile(
        name="Carlos",
        experience="3 years backend",
        skills=["Python", "Flask"],
        education="CS degree",
    )


class TestBuildUserPrompt:
    def test_contains_job_info(self):
        prompt = build_user_prompt(_sample_job(), _sample_candidate())
        assert "Backend Engineer" in prompt
        assert "Build microservices" in prompt
        assert "Python" in prompt
        assert "Docker" in prompt

    def test_contains_candidate_info(self):
        prompt = build_user_prompt(_sample_job(), _sample_candidate())
        assert "Carlos" in prompt
        assert "3 years backend" in prompt
        assert "Flask" in prompt
        assert "CS degree" in prompt

    def test_includes_notes_when_present(self):
        candidate = CandidateProfile(
            name="Carlos",
            experience="3 years backend",
            skills=["Python"],
            education="CS degree",
            notes="Prefers remote work.",
        )
        prompt = build_user_prompt(_sample_job(), candidate)
        assert "Notes:" in prompt
        assert "Prefers remote work." in prompt

    def test_omits_notes_when_empty(self):
        candidate = CandidateProfile(
            name="Carlos",
            experience="3 years backend",
            skills=["Python"],
            education="CS degree",
            notes="",
        )
        prompt = build_user_prompt(_sample_job(), candidate)
        assert "Notes:" not in prompt

    def test_contains_json_schema_hint(self):
        prompt = build_user_prompt(_sample_job(), _sample_candidate())
        assert "compatibility_score" in prompt
        assert "recommendation" in prompt


class TestBuildMessages:
    def test_returns_three_messages(self):
        msgs = build_messages(_sample_job(), _sample_candidate())
        assert len(msgs) == 3
        assert msgs[0]["role"] == "user"
        assert msgs[1]["role"] == "assistant"
        assert msgs[2]["role"] == "user"

    def test_few_shot_in_first_message(self):
        msgs = build_messages(_sample_job(), _sample_candidate())
        assert "Example input" in msgs[0]["content"]
