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
            "Check the indicated line and the one before it: are any parentheses, quotes, "
            "or colons unmatched?"
        )
    elif "none" in sample and ("attribute" in sample or "typeerror" in sample):
        hint = (
            "Check which function produced that value; it may return None instead of "
            "the object you expected."
        )
    elif "keyerror" in sample:
        hint = "Inspect the available keys before accessing one; the key may have a different form."
    elif "indexerror" in sample:
        hint = "Check the collection size and the last valid index; indexes usually start at zero."
    elif "nameerror" in sample:
        hint = (
            "Find where that name is defined and check that it is spelled the same way everywhere."
        )
    elif "typeerror" in sample:
        hint = "Compare the types of the values in this operation; are they compatible?"
    else:
        hint = (
            "Trace the unexpected value from where it originates to the problematic line, "
            "and check what changes."
        )
    if stage >= 2:
        hint += (
            " Add a print statement or breakpoint just before that line to inspect "
            "the actual values."
        )
    if stage >= 3:
        hint += f" In {language}, isolate a small operation that reproduces the same behavior."
    return {
        "hint": hint,
        "question": (
            "What value and type did you expect on that line, and what did you actually get?"
        ),
        "next_step": "Try a small check and share the new result or error.",
    }


def coach(
    *, language: str, level: str, question: str, code: str, error: str, stage: int
) -> tuple[dict[str, str], str]:
    """Return English hint-first coaching and the name of the configured backend."""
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
        raise RuntimeError(f"The AI provider did not respond: {exc}") from exc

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
            "question": "Which part of the hint can you check first?",
            "next_step": "Try one small change and observe the result.",
        }
    if not coaching["hint"].strip():
        raise RuntimeError("The provider returned an empty hint")
    return coaching, model
