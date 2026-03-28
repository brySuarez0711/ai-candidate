from __future__ import annotations


class JobDescriptionConfig:
    DESCRIPTION: str = (
        "Título: Backend Developer Senior — Plataforma de Talento Humano\n"
        "Empresa: Evaluar.com (Quito, Ecuador)\n"
        "Descripción: Buscamos un desarrollador backend senior con experiencia en Python y Node.js "
        "para diseñar, construir y mantener microservicios escalables en nuestra plataforma de "
        "talento humano.\n"
        "Requisitos clave: Python, Node.js, PostgreSQL, Docker, Kubernetes, CI/CD, APIs REST, "
        "arquitectura de microservicios, 4+ años de experiencia."
    )

    @classmethod
    def get(cls) -> str:
        return cls.DESCRIPTION.strip()
