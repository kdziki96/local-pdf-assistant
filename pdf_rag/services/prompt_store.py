import json
from typing import Dict, Optional

from pdf_rag.core.config import SAVED_PROMPTS_PATH
from pdf_rag.services.language_config import default_system_prompt, normalize_language


def load_saved_prompts() -> Dict[str, str]:
    if not SAVED_PROMPTS_PATH.exists():
        return {}

    with SAVED_PROMPTS_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        return {}

    return {str(key): str(value) for key, value in data.items()}


def save_prompts(prompts: Dict[str, str]) -> None:
    SAVED_PROMPTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with SAVED_PROMPTS_PATH.open("w", encoding="utf-8") as file:
        json.dump(prompts, file, ensure_ascii=False, indent=2)


def get_prompt(language: str | None) -> str:
    normalized = normalize_language(language)
    saved = load_saved_prompts()
    return saved.get(normalized) or default_system_prompt(normalized)


def set_prompt(language: str | None, prompt: str) -> str:
    normalized = normalize_language(language)
    saved = load_saved_prompts()
    saved[normalized] = prompt
    save_prompts(saved)
    return prompt


def reset_prompt(language: str | None) -> str:
    normalized = normalize_language(language)
    saved = load_saved_prompts()
    if normalized in saved:
        del saved[normalized]
        save_prompts(saved)
    return default_system_prompt(normalized)


def prompt_payload(language: str | None) -> Dict[str, Optional[str]]:
    normalized = normalize_language(language)
    saved = load_saved_prompts()
    return {
        "language": normalized,
        "prompt": saved.get(normalized) or default_system_prompt(normalized),
        "default_prompt": default_system_prompt(normalized),
        "is_custom": normalized in saved,
    }
