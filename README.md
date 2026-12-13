# Code Coach: hint-first programming tutor

An AI-assisted application that helps learners debug code without immediately giving away the complete solution. A learner shares a snippet, an error, and what they were trying to do; the tutor returns a graduated hint, a reasoning question, and a small next step. The MLOps project separates the web UI from the API, records latency and feedback, and makes the model provider configurable.

## Run locally on Windows

Requires Python 3.11 or newer. From PowerShell in the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
pre-commit install
```

Start the API in one terminal:

```powershell
.\.venv\Scripts\uvicorn.exe code_tutor.api:app --reload
```

Start the UI in a second terminal:

```powershell
.\.venv\Scripts\streamlit.exe run src/code_tutor/ui.py
```

Open `http://localhost:8501`. Without an API key, the tutor runs in local demo mode with basic hints for common errors. For generative responses, configure a key for a provider compatible with the Chat Completions API:

```powershell
$env:TUTOR_API_KEY = "your-key"
$env:TUTOR_API_BASE_URL = "https://api.openai.com/v1"
$env:TUTOR_MODEL = "gpt-4o-mini"
```

Then restart the API. `TUTOR_API_BASE_URL` can point to another compatible provider without code changes.

## API endpoints

- `POST /coach`: returns a hint, a Socratic question, a next step, and a request ID.
- `POST /feedback`: records a positive or negative rating linked to the request ID.
- `GET /health`: service status and configured backend mode.
- `GET /metrics`: Prometheus request, feedback, and latency metrics.
- `GET /docs`: interactive API documentation.

Telemetry records the language, skill level, hint stage, backend, timestamp, request ID, and rating. It does not store submitted code or error text. If a third-party model provider is configured, the submitted code and context are sent to that provider to generate the hint; do not include secrets or sensitive code.

## Docker

With Docker Desktop running:

```powershell
docker compose up --build
```

The UI is at `http://localhost:8501`; the API documentation is at `http://localhost:8000/docs`. To use a generative model, set `TUTOR_API_KEY` in the environment before starting Compose. Demo mode remains available without it.

Prometheus scrapes the API every 15 seconds at `http://localhost:9090`. Its rules flag a provider error rate above 5% or p95 latency above two seconds when sustained for five minutes. No notification channel is configured.

## CI and development workflow

GitHub Actions runs Ruff linting, formatting checks, and pytest on each push and pull request. Local hooks are installed with `pre-commit install`. Provider, generation, hint-stage, and prompt settings are in `src/code_tutor/conf/config.yaml` and are loaded with Hydra.

The local Git workflow uses `main` for stable releases and `dev` for integration. Create `feature/name` or `bugfix/name` branches from `dev`, merge them back into `dev`, and create `release/version` when preparing a release. This is a solo project, so no team access needs to be configured. A personal Git remote is not connected yet; GitHub Actions will run after the repository is published and connected.

The base scaffold was generated from the local Cookiecutter template in `templates/cookiecutter-code-tutor/`. To generate another scaffold from PowerShell:

```powershell
python -m cookiecutter templates/cookiecutter-code-tutor --no-input --config-file .cookiecutter-config.yaml --output-dir <parent-folder>
```

## Project reports

- [Sprint A report](reports/sprint_a.md)
- [Sprint B final report](reports/README.md)
- [Sprint B report shortcut](reports/sprint_b.md)

Validate the final report with `python reports/validate_report.py`.

## Suggested next improvements

Build a tutor evaluation set reviewed by instructors, track prompt/model versions and response-quality metrics, deploy the API and UI to a cloud service if required, and add alerts for errors, latency, and low feedback ratings. The tutor never executes submitted code.
