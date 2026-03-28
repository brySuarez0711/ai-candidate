from __future__ import annotations


def normalize_skills(skills: str | list[str]) -> list[str]:
    if isinstance(skills, list):
        return [s.strip() for s in skills if isinstance(s, str) and s.strip()]
    if isinstance(skills, str):
        return [part.strip() for part in skills.split(",") if part.strip()]
    return []
