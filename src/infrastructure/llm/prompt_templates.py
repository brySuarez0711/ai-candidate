from __future__ import annotations

from src.domain.entities import CandidateProfile, JobDescription

SYSTEM_PROMPT = (
    "You are an expert HR analyst and talent acquisition specialist. "
    "Your task is to evaluate the compatibility between a job description and a candidate profile. "
    "Reason step by step: first identify key requirements, then match them against the candidate's background, "
    "and finally produce a structured JSON assessment."
)

_FEW_SHOT_EXAMPLE = """
Example input:
- Job: "Senior Backend Engineer — 5+ years Python, experience with AWS, CI/CD, team leadership."
- Candidate: "4 years Python, 2 years AWS Lambda, built CI/CD pipelines, no leadership experience."

Example output:
{
  "compatibility_score": 68,
  "strengths": ["Solid Python experience", "Hands-on AWS Lambda and CI/CD"],
  "gaps": ["Below the 5-year threshold", "No team leadership experience"],
  "recommendation": "review",
  "summary": "The candidate covers most technical requirements but falls short on seniority and leadership."
}
""".strip()

_USER_TEMPLATE = """
Analyze the following job description and candidate profile.

## Job Description
{job_description}

## Candidate Profile
{candidate_profile}

Respond ONLY with a valid JSON object using this exact schema (no markdown fences):
{{
  "compatibility_score": <int 0-100>,
  "strengths": [<string>, ...],
  "gaps": [<string>, ...],
  "recommendation": "<advance | review | reject>",
  "summary": "<string>"
}}
""".strip()


def build_job_text(job: JobDescription) -> str:
    parts = [f"Title: {job.title}", f"Description: {job.description}"]
    if job.requirements:
        parts.append("Requirements: " + ", ".join(job.requirements))
    return "\n".join(parts)


def build_candidate_text(candidate: CandidateProfile) -> str:
    parts = [f"Name: {candidate.name}", f"Experience: {candidate.experience}"]
    if candidate.skills:
        parts.append("Skills: " + ", ".join(candidate.skills))
    if candidate.education:
        parts.append(f"Education: {candidate.education}")
    if candidate.notes.strip():
        parts.append(f"Notes: {candidate.notes.strip()}")
    return "\n".join(parts)


def build_user_prompt(job: JobDescription, candidate: CandidateProfile) -> str:
    return _USER_TEMPLATE.format(
        job_description=build_job_text(job),
        candidate_profile=build_candidate_text(candidate),
    )


def build_messages(job: JobDescription, candidate: CandidateProfile) -> list[dict]:
    return [
        {"role": "user", "content": _FEW_SHOT_EXAMPLE},
        {"role": "assistant", "content": "Understood. I will follow that format."},
        {"role": "user", "content": build_user_prompt(job, candidate)},
    ]
