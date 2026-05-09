import json
from functools import lru_cache
from typing import Any, Dict

from pdf_rag.core.config import LANGUAGE_CONFIG_PATH


@lru_cache(maxsize=1)
def language_config() -> Dict[str, Any]:
    with LANGUAGE_CONFIG_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def supported_languages() -> Dict[str, Dict[str, Any]]:
    return language_config()["languages"]


def default_language() -> str:
    return str(language_config().get("default_language", "en"))


def normalize_language(language: str | None) -> str:
    languages = supported_languages()
    if language in languages:
        return str(language)
    return default_language()


def language_label(language: str | None) -> str:
    normalized = normalize_language(language)
    return str(supported_languages()[normalized]["label"])


def default_system_prompt(language: str | None) -> str:
    normalized = normalize_language(language)
    return str(supported_languages()[normalized]["system_prompt"])


def no_context_answer(language: str | None) -> str:
    normalized = normalize_language(language)
    return str(supported_languages()[normalized]["no_context_answer"])
