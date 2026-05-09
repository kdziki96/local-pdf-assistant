from pathlib import Path
from typing import Dict, Optional, Tuple

from pypdf import PdfReader

from pdf_rag.core.config import PDF_DIR
from pdf_rag.parsing.pdf_parser import iter_pdf_files
from pdf_rag.services.language_config import default_language, language_label, supported_languages


_cached_signature: Optional[Tuple[Tuple[str, int, int], ...]] = None
_cached_language: Optional[str] = None


def pdf_signature() -> Tuple[Tuple[str, int, int], ...]:
    try:
        pdf_paths = list(iter_pdf_files(PDF_DIR))
    except FileNotFoundError:
        return ()

    return tuple(
        (str(path.resolve()), path.stat().st_mtime_ns, path.stat().st_size)
        for path in pdf_paths
    )


def score_text(text: str) -> Dict[str, int]:
    lowered = text.lower()
    languages = supported_languages()
    scores = {language: 0 for language in languages}

    for language, options in languages.items():
        markers = options.get("markers", [])
        for marker in markers:
            scores[language] += lowered.count(f" {marker} ")

        special_chars = str(options.get("special_chars", ""))
        scores[language] += sum(lowered.count(char) for char in special_chars)

    return scores


def extract_sample_text(pdf_path: Path, max_pages: int = 5) -> str:
    reader = PdfReader(str(pdf_path))
    parts = []

    for page_idx, page in enumerate(reader.pages):
        if page_idx >= max_pages:
            break

        text = page.extract_text() or ""
        if text:
            parts.append(text)

    return "\n".join(parts)


def detect_document_language() -> str:
    global _cached_language, _cached_signature

    signature = pdf_signature()
    if _cached_signature == signature and _cached_language:
        return _cached_language

    scores = {language: 0 for language in supported_languages()}

    try:
        pdf_paths = list(iter_pdf_files(PDF_DIR))
    except FileNotFoundError:
        return default_language()

    for pdf_path in pdf_paths:
        text = extract_sample_text(pdf_path)
        for language, score in score_text(text).items():
            scores[language] += score

    best_language = max(scores, key=scores.get)
    if scores[best_language] == 0:
        _cached_signature = signature
        _cached_language = default_language()
        return _cached_language

    _cached_signature = signature
    _cached_language = best_language
    return _cached_language


def clear_document_language_cache() -> None:
    global _cached_language, _cached_signature
    _cached_language = None
    _cached_signature = None


def detected_language_label() -> str:
    return language_label(detect_document_language())
