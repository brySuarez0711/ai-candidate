from __future__ import annotations

import json
import logging
import sys

import click

from src.application.dtos import ScreeningRequest
from src.application.screen_candidate import ScreenCandidateUseCase
from src.application.skills_input import normalize_skills
from src.application.validators import InputValidator
from src.domain.exceptions import DomainError
from src.infrastructure.config import settings
from src.infrastructure.llm.openai_adapter import OpenAIAdapter


def _setup_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def _candidate_from_json(data: object) -> tuple[str, str, list[str], str, str]:
    if not isinstance(data, dict):
        raise click.ClickException("Candidate JSON must be an object.")
    required = ("name", "experience", "skills", "education")
    missing = [k for k in required if k not in data]
    if missing:
        raise click.ClickException(f"Candidate JSON missing keys: {', '.join(missing)}")
    name = data["name"]
    experience = data["experience"]
    education = data["education"]
    notes = data.get("notes", "")
    if not isinstance(name, str) or not isinstance(experience, str) or not isinstance(education, str):
        raise click.ClickException("name, experience, and education must be strings.")
    if not isinstance(notes, str):
        raise click.ClickException("notes must be a string.")
    skills_raw = data["skills"]
    if not isinstance(skills_raw, (str, list)):
        raise click.ClickException("skills must be a string or a JSON array of strings.")
    skills = normalize_skills(skills_raw)
    return name, experience, skills, education, notes


@click.command()
@click.option(
    "--job",
    "job_text",
    default=None,
    help="Job description text (or use --job-file).",
)
@click.option(
    "--job-file",
    "job_file",
    type=click.Path(exists=True),
    default=None,
    help="Path to a file containing the job description.",
)
@click.option(
    "--candidate-json",
    "candidate_json_path",
    type=click.Path(exists=True),
    required=True,
    help='JSON file with keys: name, experience, skills (comma-separated string or array), education, notes (optional).',
)
def main(
    job_text: str | None,
    job_file: str | None,
    candidate_json_path: str,
) -> None:
    """AI Candidate Screener — evaluate candidate-job compatibility."""
    _setup_logging()

    job_description = _resolve_input(job_text, job_file, "job description")

    with open(candidate_json_path, encoding="utf-8") as f:
        candidate_data = json.load(f)
    name, experience, skills, education, notes = _candidate_from_json(candidate_data)

    adapter = OpenAIAdapter()
    use_case = ScreenCandidateUseCase(
        llm=adapter,
        validator=InputValidator(max_length=settings.MAX_INPUT_LENGTH),
    )
    request = ScreeningRequest(
        job_description=job_description,
        name=name,
        experience=experience,
        skills=skills,
        education=education,
        notes=notes,
    )

    try:
        response = use_case.execute(request)
    except DomainError as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)

    output = {
        "compatibility_score": response.compatibility_score,
        "strengths": response.strengths,
        "gaps": response.gaps,
        "recommendation": response.recommendation,
        "summary": response.summary,
    }
    click.echo(json.dumps(output, indent=2, ensure_ascii=False))


def _resolve_input(text: str | None, filepath: str | None, label: str) -> str:
    if text:
        return text
    if filepath:
        with open(filepath, encoding="utf-8") as f:
            return f.read()
    click.echo(f"Enter the {label} (end with Ctrl-D):", err=True)
    return sys.stdin.read()


if __name__ == "__main__":
    main()
