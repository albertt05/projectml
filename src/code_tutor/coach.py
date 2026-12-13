"""Prompt construction and provider integration for the programming coach."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from hydra import compose, initialize_config_dir
from omegaconf import DictConfig

CONFIG_DIR = Path(__file__).parent / "conf"


def _config() -> DictConfig:
    with initialize_config_dir(config_dir=str(CONFIG_DIR.resolve()), version_base=None):
        return compose(config_name="config")


def _demo_coaching(language: str, code: str, error: str, stage: int) -> dict[str, str]:
    """Helpful offline response so the app is usable before a model provider is configured."""
    sample = f"{error}\n{code}".lower()
    if "indent" in sample or "unexpected" in sample or "syntaxerror" in sample:
        hint = (
            "Mira la línea indicada y la anterior: ¿paréntesis, comillas o dos puntos "
            "quedaron sin pareja?"
        )
    elif "none" in sample and ("attribute" in sample or "typeerror" in sample):
        hint = (
            "Comprueba qué función produjo ese valor: quizá devuelve None en lugar "
            "del objeto esperado."
        )
    elif "keyerror" in sample:
        hint = (
            "Inspecciona las claves disponibles antes de acceder; quizá la clave tiene otra forma."
        )
    elif "indexerror" in sample:
        hint = "Revisa el tamaño de la colección y el último índice válido; suelen empezar en cero."
    elif "nameerror" in sample:
        hint = (
            "Busca dónde se define ese nombre y comprueba que esté escrito igual "
            "en todos los sitios."
        )
    elif "typeerror" in sample:
        hint = "Compara los tipos de los valores que intervienen en la operación; ¿son compatibles?"
    else:
        hint = (
            "Sigue el valor que te sorprende desde su origen hasta la línea problemática "
            "y comprueba qué cambia."
        )
    if stage >= 2:
        hint += (
            " Añade una impresión o un punto de interrupción justo antes para ver "
            "los valores reales."
        )
    if stage >= 3:
        hint += (
            f" En {language}, aísla una operación pequeña que reproduzca el mismo comportamiento."
        )
    return {
        "hint": hint,
        "question": "¿Qué valor y tipo esperabas en esa línea, y qué valor recibes realmente?",
        "next_step": "Prueba una comprobación pequeña y comparte el nuevo resultado o error.",
    }


def coach(
    *, language: str, level: str, question: str, code: str, error: str, stage: int
) -> tuple[dict[str, str], str]:
    """Return hint-first coaching and the name of the configured backend."""
    config = _config()
    api_key = os.getenv("TUTOR_API_KEY", "").strip()
    base_url = os.getenv("TUTOR_API_BASE_URL", str(config.provider.base_url)).rstrip("/")
    model = os.getenv("TUTOR_MODEL", str(config.provider.model))
    if not api_key:
        return _demo_coaching(
            language, code, error, min(stage, int(config.hints.max_stage))
        ), "offline-demo"

    user_content = {
        "language": language,
        "level": level,
        "hint_stage": stage,
        "question": question,
        "error_message": error,
        "code": code,
    }
    body = json.dumps(
        {
            "model": model,
            "temperature": float(config.generation.temperature),
            "max_tokens": int(config.generation.max_tokens),
            "messages": [
                {"role": "system", "content": str(config.prompt.system)},
                {"role": "user", "content": json.dumps(user_content, ensure_ascii=False)},
            ],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=int(config.provider.timeout_seconds)) as response:
            payload: dict[str, Any] = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"El proveedor de IA no respondió: {exc}") from exc

    content = payload["choices"][0]["message"]["content"]
    try:
        result = json.loads(content)
        coaching = {
            "hint": str(result.get("hint", "")),
            "question": str(result.get("question", "")),
            "next_step": str(result.get("next_step", "")),
        }
    except (json.JSONDecodeError, AttributeError):
        coaching = {
            "hint": str(content),
            "question": "¿Qué parte de la pista puedes comprobar primero?",
            "next_step": "Prueba un cambio pequeño y observa el resultado.",
        }
    if not coaching["hint"].strip():
        raise RuntimeError("El proveedor devolvió una pista vacía")
    return coaching, model
