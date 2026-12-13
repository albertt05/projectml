# Sprint A Report — Code Coach

**Project:** Code Coach: hint-first programming tutor  
**Author:** individual project — add name and student ID  
**Week:** Sprint A  
**Report status:** describes the local implementation available on December 13, 2026.

## 1. Project description

Code Coach is an application that helps learners debug programs without solving their assignments for them. The learner selects a programming language and skill level, pastes a code snippet, describes what they were trying to do, and optionally adds an error message. The tutor returns a hint, a question that guides the learner's reasoning, and a small next step. The amount of help can be increased in three stages.

The project addresses a learning problem: complete answers can hide the reasoning needed to learn debugging. Code Coach instead encourages learners to inspect values and types, reproduce a failure, and try a correction. The interface supports Python, JavaScript, Java, C++, and Other.

The application has a Streamlit UI and a FastAPI service. Without credentials, it runs in local demo mode and offers basic hints for common errors. With an API key and a compatible Chat Completions provider, it sends the context to the configured model. The endpoint and model can be changed without editing source code. Submitted code is never executed. Local usage logs store metadata and feedback, but omit submitted code and error text.

The Sprint A goal is to establish a reproducible foundation for the rest of the course: a Python package layout, declared dependencies, Hydra-managed generation settings, Docker containers, initial tests, linting, and local hooks. This is an individual project. There is no cloud deployment or connected Git remote yet, so remote GitHub Actions runs remain pending.

## 2. Initial scope and requirements

1. Accept programming language, skill level, question, code, optional error, and hint stage.
2. Return a hint, a reasoning question, and a next step.
3. Support local demo mode without an API key.
4. Provide a web UI and a documented API.
5. Measure requests and latency; collect positive or negative feedback.
6. Do not store submitted code or error messages in usage logs.
7. Run lint and tests in CI and package the application with Docker.

## 3. Architecture

```mermaid
flowchart LR
    U[Learner] --> UI[Streamlit]
    UI --> API[FastAPI]
    API --> C[Code Coach]
    C -->|no key| D[Local demo hints]
    C -->|configured key| LLM[Compatible model provider]
    API --> M[/Prometheus metrics/]
    API --> LOG[Usage and feedback logs]
```

The API does not persist request text. When an external provider is configured, submitted code and error context are sent to that provider to generate a response; users should not paste secrets or sensitive code.

## 4. Repository layout

```text
projectml/
├── .github/workflows/ci.yml
├── reports/
├── src/code_tutor/
│   ├── api.py
│   ├── coach.py
│   ├── ui.py
│   └── conf/config.yaml
├── templates/cookiecutter-code-tutor/
├── tests/
├── Dockerfile
├── docker-compose.yml
└── pyproject.toml
```

The local Cookiecutter template is in `templates/cookiecutter-code-tutor/`. The base scaffold was generated with Cookiecutter; the UI, coaching flow, configuration, and tests were then added to it.

## 5. Technical decisions

| Decision | Rationale |
|---|---|
| Python with a `src` layout | Separates the importable package from configuration and documentation. |
| FastAPI | Serves the coaching flow and provides OpenAPI documentation at `/docs`. |
| Streamlit | Makes it quick to try a web UI without building a separate frontend. |
| Hydra | Centralizes provider, model, temperature, token limit, timeout, and prompt settings in YAML. |
| Docker Compose | Starts the API and UI together for local development. |
| Prometheus | Exposes request, feedback, and latency metrics at `/metrics`. |
| Local demo mode | Keeps the application usable without model-provider credentials. |

## 6. Sprint A checklist

- [x] Base scaffold generated from a local Cookiecutter template.
- [x] Local Git repository initialized with `main` and `dev` branches.
- [x] Workflow documented: `feature/*` and `bugfix/*` from `dev`; `release/*` for preparing releases.
- [x] Direct dependencies declared in `pyproject.toml`.
- [x] Dockerfile and Docker Compose build successfully.
- [x] Inference settings configured with Hydra.
- [x] CI workflow configured with Ruff, formatting checks, and pytest.
- [x] Two local tests implemented and run successfully.
- [x] Pre-commit installed; Ruff hooks run successfully.
- [x] API and UI started in containers; `/health` and `/coach` responded in an internal container check.
- [ ] Connect a personal Git remote so GitHub Actions can run on push.
- [ ] Add the student's name and ID.

## 7. Sprint A outcome

The base supports package installation, starting the API and UI in containers, and checking the coaching endpoints in demo mode. Local checks completed: `ruff check`, `ruff format --check`, `pytest` (2 passed), pre-commit, and `docker compose build`. No GitHub remote is configured, so the presence of the workflow file does not mean it has run in GitHub Actions.

## 8. Planned Sprint B work

- Evaluate responses using representative cases and a human-reviewed rubric.
- Try the generative provider with a personal key and record the model and prompt used.
- Deploy to the cloud if required by the course and document actual costs.
- Review metrics, data privacy, and the learner experience.
- Complete the final report with measured results and real evidence.
