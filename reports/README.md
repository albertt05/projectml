# Project Sprint B — Final Report

**Project:** Code Coach: hint-first programming tutor  
**Student:** individual project; student name and ID were not provided in this workspace  
**Week:** 12 — final integration and submission  
**Report status:** filled from the current repository and local verification. Cloud deployment and a real LLM-provider run are explicitly reported as not performed.

## Executive summary

Code Coach is a programming-debugging tutor with a Streamlit UI and a FastAPI service. A learner submits a code snippet, an error, and the intended behavior. The tutor responds with a graduated hint, a reasoning question, and a next step. Without credentials it uses local demo rules; with a configured key it calls a compatible Chat Completions provider. The learner's submitted code and error are not written to local usage logs, and submitted code is never executed.

Sprint B adds an active Prometheus scrape configuration and alert rules for provider error rate and p95 latency. Docker Compose runs the API, UI, and Prometheus together. The project has two tests, Ruff checks, local pre-commit hooks, and a report validator. A GitHub Actions workflow runs the same quality checks when the repository is pushed to a remote. No remote is configured because this is an individual local repository.

## 1. Project and contributors

**1. Contributors.** This is an individual project. Student name and ID are not present in the workspace; the author should add them before institutional submission.

**2. Problem and objective.** Learners often receive complete answers that skip the debugging process. Code Coach aims to help them find and understand errors through hints rather than completing their assignments for them.

**3. Third-party software and AI assistance.** Runtime components include FastAPI, Streamlit, Hydra/OmegaConf, Prometheus Client, and Docker Compose. Codex assisted with project design, implementation, and report drafting; the student should disclose this assistance according to course policy. A compatible hosted model is optional and was not used during local validation.

## 2. Coding environment

**4. Python and dependency management.** The package uses Python 3.11 or newer and declares its direct runtime and development dependencies in `pyproject.toml`. It uses a `src/code_tutor/` package layout.

**5. Project template.** The base scaffold was generated with the repository's local Cookiecutter template in `templates/cookiecutter-code-tutor/`. Application-specific API, UI, configuration, tests, and monitoring were added to the generated base.

**6. Code quality.** Ruff checks lint and formatting. Pre-commit is installed locally and runs the Ruff hooks. The tutor prompt treats submitted code and error text as untrusted data and instructs the model not to execute code.

## 3. Version control and CI

**7. Tests.** Two pytest tests cover progressive offline hints and the API/feedback logging behavior. The logging check confirms that the code snippet and error text are not persisted.

**8. Git repository and branches.** The local repository is on `main` for the final submission. The documented workflow uses `dev` for integration and `feature/*`, `bugfix/*`, and `release/*` branches as needed. This solo project has no team access to grant.

**9. CI.** `.github/workflows/ci.yml` runs Ruff lint, Ruff format checks, pytest, and the report validator on push and pull request. These checks have been run locally. No GitHub Actions run exists because no remote has been configured.

**10. Data versioning.** The application does not train a model or depend on a training dataset, so DVC is not used.

## 4. Reproducibility, debugging, and experiment tracking

**11. Configuration.** Hydra loads provider, model, timeout, temperature, token limit, prompt, and hint-stage settings from `src/code_tutor/conf/config.yaml`. Environment variables can override the provider URL, model, and API key.

**12. Reproducibility.** Dependencies are declared and the application is containerized. There is no dependency lockfile, so exact transitive dependency reproduction is not guaranteed.

**13. Training and experiments.** There is no custom model training or hyperparameter search. The service uses either rule-based offline hints or an optional pretrained model provider.

**14. Logs and profiling.** The API measures request duration and increments success/error counters. It logs request metadata and feedback, but not submitted code, questions, or error messages. No load test or detailed CPU/memory profiling was run.

## 5. Cloud and cost

**15. Cloud services.** No cloud provider, virtual machine, object bucket, or managed model service was configured. The application runs locally in Docker.

**16. Cloud training and artifacts.** Not applicable: there is no model training job, cloud artifact store, or remote model registry.

**17. Cost.** Cloud spend was **0** because no cloud resources were provisioned. No paid generative provider was called during validation; model-provider usage cost was therefore **0** for these checks.

**18. Cloud evidence.** There are no cloud screenshots because the project was not deployed to cloud. The local Prometheus UI is available at `http://localhost:9090` when Compose is running.

## 6. Deployment and monitoring

**19. API.** `POST /coach` returns a hint, a reasoning question, a next step, the backend name, and a request ID. `POST /feedback` records a rating. `/health`, `/metrics`, and `/docs` provide service status, metrics, and interactive API documentation.

**20. User interface.** Streamlit presents language and skill-level selectors, code and error inputs, hint stages, example prompts, and feedback controls. All interface text and tutor responses are in English.

**21. Container deployment.** `docker compose up -d --build` starts the API, UI, and Prometheus. The UI is available at `http://localhost:8501`, the API docs at `http://localhost:8000/docs`, and Prometheus at `http://localhost:9090`.

**22. Monitoring.** Prometheus scrapes `api:8000/metrics` every 15 seconds. Alert rules flag provider error rates over 5% and p95 request latency over two seconds, sustained for five minutes. The rules are visible in Prometheus; no Alertmanager or notification channel is configured.

**23. Functional and load testing.** Local API `/health` and `/coach` requests succeeded in demo mode. Two automated tests passed. No concurrency/load test was performed, and no real external model call was evaluated.

**24. Privacy.** Usage CSV stores language, level, hint stage, backend, request ID, and timestamp. Feedback CSV stores request ID, rating, and timestamp. Submitted code, prompt, and error text are not saved locally. When a hosted provider is configured, submitted code and context are sent to that provider; users should not include secrets or sensitive code.

## 7. Overall discussion

**25. Extras.** Offline demo responses, three hint stages, user feedback, Prometheus metrics, alert rules, a local Cookiecutter template, CI, pre-commit hooks, and a report validator were included.

**26. Architecture.**

```mermaid
flowchart LR
    U[Learner] --> UI[Streamlit]
    UI --> API[FastAPI]
    API --> COACH[Code Coach]
    COACH --> DEMO[Offline demo hints]
    COACH --> PROVIDER[Optional compatible LLM provider]
    API --> METRICS[/metrics]
    PROM[Prometheus] -->|scrapes every 15 seconds| API
    PROM --> RULES[Error-rate and p95-latency rules]
    API --> LOG[Metadata and feedback CSV]
```

**27. Main challenges.** Keeping the tutor useful without credentials while preserving a clean path to a hosted model, and instrumenting the API without storing learners' source code, were the main design challenges.

**28. Limitations.** The actual generative provider was not configured or evaluated. There is no cloud deployment, remote Git origin, load test, Alertmanager, or student-supplied identity in this workspace. The offline demo is a deterministic set of common-error hints, not a trained ML model.

**29. Individual contribution and AI-tool disclosure.** The student is the sole project owner. Codex was used as an AI coding assistant for implementation, documentation, report structure, and local verification. The student should review the final work and follow the institution's disclosure rules.

## Module checklist

| Course area | Status | Evidence / limitation |
|---|---|---|
| M1 — Development environment | Complete | Python package and local virtual environment instructions. |
| M2 — Organization and version control | Complete locally | Cookiecutter scaffold, `pyproject.toml`, local Git, `main`/`dev` workflow; no remote or collaborators. |
| M3 — Reproducibility | Complete for local deployment | Docker, Compose, Hydra configuration; no dependency lockfile. |
| M4 — Debugging, profiling, and logging | Partial | Request latency and privacy-conscious metadata logs; no load test or resource profiling. |
| M5 — Continuous integration | Configured and locally validated | Ruff, format, pytest, and report validation in GitHub Actions; remote Actions not run without a remote. |
| Sprint A | Complete | Initial scaffold, API/UI, Docker, CI, tests, and hooks. |
| M6 — Cloud | Not used | No cloud resources or cloud costs. |
| M7 — Deployment | Complete locally | API and UI run in Docker Compose; no cloud deployment. |
| M8 — Monitoring | Complete locally | Prometheus scrape and alert rules; no notification channel. |
| M9 — Scalable applications | Not implemented | Single local instance; no distributed training or inference. |
| M10 — Extra | Partial | Documentation, hint levels, feedback, and alerts; no HPO or HPC work. |
| Sprint B | Complete locally | Final integration, architecture, report, and report validation. |

## Submission checklist

- [x] Relevant local project components integrated and documented.
- [x] Prometheus monitoring is connected to the API and alert rules are configured.
- [x] Final architecture diagram is included above.
- [x] Report structure and required content validated with `python reports/validate_report.py`.
- [x] Code and report committed on the local `main` branch.
- [ ] Student name and ID added by the author.
- [ ] Push to a personal remote if remote GitHub Actions evidence is required.
