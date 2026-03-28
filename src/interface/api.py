from __future__ import annotations

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from src.application.dtos import ScreeningRequest
from src.application.screen_candidate import ScreenCandidateUseCase
from src.application.skills_input import normalize_skills
from src.application.validators import InputValidator
from src.domain.exceptions import (
    DomainError,
    InvalidInputError,
    InvalidLLMResponseError,
    LLMConnectionError,
)
from src.infrastructure.config import settings
from src.infrastructure.job_description import JobDescriptionConfig
from src.infrastructure.llm.openai_adapter import OpenAIAdapter

app = FastAPI(title="AI Candidate Screener", version="0.1.0")


class ScreenRequestBody(BaseModel):
    name: str = Field(..., min_length=1)
    experience: str = Field(..., min_length=1)
    skills: str | list[str]
    education: str = Field(..., min_length=1)
    notes: str = ""


@app.exception_handler(InvalidInputError)
async def invalid_input_handler(request: Request, exc: InvalidInputError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.exception_handler(LLMConnectionError)
async def llm_connection_handler(request: Request, exc: LLMConnectionError) -> JSONResponse:
    return JSONResponse(status_code=502, content={"detail": str(exc)})


@app.exception_handler(InvalidLLMResponseError)
async def llm_response_handler(request: Request, exc: InvalidLLMResponseError) -> JSONResponse:
    return JSONResponse(status_code=502, content={"detail": str(exc)})


@app.exception_handler(DomainError)
async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.post("/screen")
async def screen(body: ScreenRequestBody) -> dict:
    job_description = JobDescriptionConfig.get()

    skills = normalize_skills(body.skills)
    adapter = OpenAIAdapter()
    use_case = ScreenCandidateUseCase(
        llm=adapter,
        validator=InputValidator(max_length=settings.MAX_INPUT_LENGTH),
    )
    response = use_case.execute(
        ScreeningRequest(
            job_description=job_description,
            name=body.name,
            experience=body.experience,
            skills=skills,
            education=body.education,
            notes=body.notes,
        )
    )
    return {
        "compatibility_score": response.compatibility_score,
        "strengths": response.strengths,
        "gaps": response.gaps,
        "recommendation": response.recommendation,
        "summary": response.summary,
    }


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


def run() -> None:
    uvicorn.run("src.interface.api:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    run()
