# AI Candidate Screener

Herramienta que automatiza el análisis de compatibilidad entre un candidato y una vacante usando un LLM (OpenAI). Arquitectura hexagonal, Python, principios SOLID.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and set your OPENAI_API_KEY
```

## Uso

### Texto directo

```bash
python -m src.interface.cli \
  --job "Senior Backend Engineer — 5+ years Python, AWS, CI/CD" \
  --candidate "4 years Python, 2 years AWS Lambda, built CI/CD pipelines"
```

### Desde archivos

```bash
python -m src.interface.cli --job-file job.txt --candidate-file candidate.txt
```

### Modo interactivo

```bash
python -m src.interface.cli
# Ingresa la descripción del puesto, luego Ctrl-D, luego el perfil del candidato
```

### API (FastAPI)

```bash
# Iniciar el servidor
python -m src.interface.api
```

```bash
# Ejemplo de curl para POST /screen
curl --location --request POST 'http://localhost:8000/screen' \
--header 'Content-Type: application/json' \
--data-raw '{
    "name": "María Fernández López",
    "experience": "5 años como desarrolladora backend. Trabajó 3 años en una fintech en Bogotá construyendo microservicios con Python (FastAPI) y PostgreSQL. Últimos 2 años en una startup de e-commerce usando Node.js (NestJS), MongoDB, y Redis. Experiencia con Docker y GitHub Actions para CI/CD. Desplegó servicios en AWS ECS pero no tiene experiencia con Kubernetes.",
    "skills": "Python, FastAPI, Node.js, NestJS, PostgreSQL, MongoDB, Redis, Docker, AWS (ECS, S3, Lambda), GitHub Actions, REST APIs, GraphQL básico, testing con pytest y Jest.",
    "education": "Ingeniería en Sistemas — Universidad Nacional de Colombia. Certificación AWS Solutions Architect Associate.",
    "notes": "No tiene experiencia con Kubernetes ni con machine learning. No ha trabajado en plataformas SaaS B2B. Tiene interés en aprender ML y ha completado cursos básicos en Coursera."
}'
```

## Output

```json
{
  "compatibility_score": 78,
  "strengths": ["5 años de experiencia en Python"],
  "gaps": ["Sin experiencia en Kubernetes"],
  "recommendation": "review",
  "summary": "El candidato presenta un perfil técnico sólido..."
}
```

## Tests

```bash
pytest
```

## Arquitectura

```
src/
├── domain/          # Entidades, value objects, puertos (sin dependencias externas)
├── application/     # Casos de uso, validadores, DTOs
├── infrastructure/  # Adaptadores: OpenAI, logging, config
└── interface/       # CLI y API (puntos de entrada)
```
