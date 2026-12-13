# Code Coach: tutor de programación con pistas

Aplicación de IA para ayudar a depurar código sin entregar la solución completa. La persona comparte un fragmento, el error y lo que intentaba hacer; el tutor devuelve una pista graduada, una pregunta para razonar y un paso pequeño para probar. Es un proyecto MLOps: separa interfaz y API, registra latencia/uso/feedback y permite cambiar el proveedor del modelo por configuración.

## Arranque local en Windows

Requiere Python 3.11 o superior. Desde PowerShell, en la carpeta del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
pre-commit install
```

Arranca la API en una primera terminal:

```powershell
.\.venv\Scripts\uvicorn.exe code_tutor.api:app --reload
```

Arranca la interfaz en una segunda terminal:

```powershell
.\.venv\Scripts\streamlit.exe run src/code_tutor/ui.py
```

Abre `http://localhost:8501`. Sin clave, el tutor usa un modo demostración local con pistas básicas sobre errores comunes. Para respuestas generativas configura una clave de un proveedor compatible con la API de chat completions:

```powershell
$env:TUTOR_API_KEY = "tu-clave"
$env:TUTOR_API_BASE_URL = "https://api.openai.com/v1"
$env:TUTOR_MODEL = "gpt-4o-mini"
```

Después, reinicia la API. `TUTOR_API_BASE_URL` permite usar un proveedor compatible distinto; no hace falta modificar el código.

## Endpoints

- `POST /coach`: devuelve pista, pregunta socrática, siguiente paso e ID de solicitud.
- `POST /feedback`: guarda una valoración positiva o negativa vinculada al ID.
- `GET /health`: estado del servicio y backend configurado.
- `GET /metrics`: contadores Prometheus y latencia de inferencia.
- `GET /docs`: documentación interactiva de la API.

La telemetría guarda solo idioma, nivel, etapa de pista, backend, fecha, ID y valoración. No guarda el código enviado ni el texto del error.

## Docker

Con Docker Desktop ejecutándose:

```powershell
docker compose up --build
```

La interfaz estará en `http://localhost:8501` y la API en `http://localhost:8000/docs`. Para usar un modelo generativo, define `TUTOR_API_KEY` en el entorno antes de iniciar Compose. Sin ella seguirá disponible el modo de demostración local.

## CI y siguientes mejoras

GitHub Actions ejecuta Ruff, comprobación del formato y pytest en cada push y pull request. Los hooks locales se configuran con `pre-commit install`. Los parámetros del proveedor, generación y límites de pistas están en `src/code_tutor/conf/config.yaml` y se cargan con Hydra. Siguientes hitos sugeridos: crear un conjunto de conversaciones evaluadas por docentes, registrar versiones de prompt y métricas de calidad, desplegar API e interfaz en la nube y crear alertas para fallos, latencia o malas valoraciones. El tutor trata el código pegado como dato y no lo ejecuta.

## Git y ramas (trabajo individual)

El flujo usa `main` para versiones estables y `dev` para integración. Para cada cambio, crea una rama `feature/nombre` o `bugfix/nombre` desde `dev`, intégrala en `dev` y, al preparar una entrega, crea `release/numero` y fusiona la versión aprobada en `main`. Al trabajar en solitario no hay permisos de equipo que conceder; si más adelante añades colaboradores, configura el acceso en el proveedor Git remoto.

## Cookiecutter

El scaffold base del proyecto se genera desde `templates/cookiecutter-code-tutor/`; después se añaden las funciones del tutor y de MLOps. Para crear un scaffold nuevo desde PowerShell, ejecuta `python -m cookiecutter templates/cookiecutter-code-tutor --no-input --config-file .cookiecutter-config.yaml --output-dir <carpeta-padre>`.

