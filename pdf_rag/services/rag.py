import re
from collections import Counter
from typing import Dict, List, Optional, Tuple

from pdf_rag.core.config import (
    MAX_SOURCES,
    MIN_SOURCES,
    PDF_DIR,
    QDRANT_COLLECTION,
    RETRIEVAL_CANDIDATES,
    SOURCE_RELATIVE_SCORE,
    KEYWORD_SCORE_WEIGHT,
    VECTOR_SCORE_WEIGHT,
)
from pdf_rag.core.schemas import RetrievedSource, SourceItem
from pdf_rag.parsing.pdf_parser import extract_chunks_from_pdf, iter_pdf_files, pdf_display_name
from pdf_rag.services.language_detection import detect_document_language
from pdf_rag.services.language_config import (
    default_system_prompt,
    language_label,
    no_context_answer,
    normalize_language,
)
from pdf_rag.services.ollama_client import ollama_chat, ollama_embed
from pdf_rag.services.vector_store import (
    build_points,
    delete_file_points,
    delete_stale_file_points,
    ensure_collection,
    qdrant,
)

TOKEN_PATTERN = re.compile(r"[\wąćęłńóśźżäöüß]+", re.IGNORECASE)
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how", "in", "is",
    "it", "of", "on", "or", "should", "the", "to", "what", "when", "where", "which",
    "with",
    "der", "die", "das", "den", "dem", "des", "und", "oder", "ist", "sind", "wie",
    "was", "wann", "wo", "welche", "welcher", "welches", "zu", "von", "mit", "für",
    "w", "i", "oraz", "jest", "są", "sa", "jak", "co", "kiedy", "gdzie", "który",
    "która", "które", "dla", "z", "na", "do",
}


def index_documents() -> Tuple[int, int]:
    ensure_collection()

    indexed_files = 0
    indexed_chunks = 0
    pdf_paths = list(iter_pdf_files(PDF_DIR))
    current_file_names = {pdf_display_name(pdf_path) for pdf_path in pdf_paths}

    delete_stale_file_points(current_file_names)

    for pdf_path in pdf_paths:
        file_name = pdf_display_name(pdf_path)
        delete_file_points(file_name)

        chunks = extract_chunks_from_pdf(pdf_path)
        if not chunks:
            print(f"WARNING: no chunks found in {pdf_path.name}")
            continue

        points = build_points(chunks)
        if not points:
            continue

        qdrant.upsert(collection_name=QDRANT_COLLECTION, points=points, wait=True)
        indexed_files += 1
        indexed_chunks += len(points)

    return indexed_files, indexed_chunks


def tokenize(text: str) -> List[str]:
    return [
        token.lower()
        for token in TOKEN_PATTERN.findall(text)
        if len(token) > 2 and token.lower() not in STOP_WORDS
    ]


def keyword_score(question: str, text: str) -> float:
    question_terms = Counter(tokenize(question))
    if not question_terms:
        return 0.0

    text_terms = Counter(tokenize(text))
    if not text_terms:
        return 0.0

    matched_weight = 0
    total_weight = sum(question_terms.values())

    for term, weight in question_terms.items():
        if text_terms[term] > 0:
            matched_weight += weight

    return matched_weight / total_weight


def combined_score(vector_score: float, keyword_score_value: float) -> float:
    total_weight = VECTOR_SCORE_WEIGHT + KEYWORD_SCORE_WEIGHT
    if total_weight <= 0:
        return vector_score

    return (
        (vector_score * VECTOR_SCORE_WEIGHT)
        + (keyword_score_value * KEYWORD_SCORE_WEIGHT)
    ) / total_weight


def filter_sources(sources: List[RetrievedSource]) -> List[RetrievedSource]:
    if not sources:
        return []

    sorted_sources = sorted(sources, key=lambda source: source.score, reverse=True)
    best_score = sorted_sources[0].score
    threshold = best_score * SOURCE_RELATIVE_SCORE

    filtered = [source for source in sorted_sources if source.score >= threshold]
    minimum = max(1, MIN_SOURCES)
    maximum = max(minimum, MAX_SOURCES)

    if len(filtered) < minimum:
        filtered = sorted_sources[:minimum]

    return filtered[:maximum]


def search_context(question: str) -> List[RetrievedSource]:
    ensure_collection()
    query_vector = ollama_embed([question])[0]

    results = qdrant.query_points(
        collection_name=QDRANT_COLLECTION,
        query=query_vector,
        limit=RETRIEVAL_CANDIDATES,
        with_payload=True,
    )

    points = getattr(results, "points", results)

    sources: List[RetrievedSource] = []
    for item in points:
        payload = item.payload or {}
        sources.append(
            RetrievedSource(
                file_name=str(payload.get("file_name", "unknown")),
                page=int(payload.get("page", 0)),
                score=float(getattr(item, "score", 0.0)),
                vector_score=float(getattr(item, "score", 0.0)),
                keyword_score=0.0,
                text=str(payload.get("text_raw", "")),
            )
        )

    for source in sources:
        source.keyword_score = keyword_score(question, source.text)
        source.score = combined_score(source.vector_score, source.keyword_score)

    return filter_sources(sources)


def public_sources(sources: List[RetrievedSource]) -> List[SourceItem]:
    return [
        SourceItem(
            file_name=source.file_name,
            page=source.page,
            score=source.score,
            vector_score=source.vector_score,
            keyword_score=source.keyword_score,
        )
        for source in sources
    ]


def build_prompt(
    question: str,
    sources: List[RetrievedSource],
    language: str,
    system_prompt: Optional[str] = None,
) -> List[Dict[str, str]]:
    language = normalize_language(language)
    context_blocks = []

    for src in sources:
        context_blocks.append(
            "[SOURCE] "
            f"File={src.file_name} | "
            f"Page={src.page}\n"
            f"{src.text}"
        )

    context = "\n\n".join(context_blocks)
    final_system_prompt = system_prompt.strip() if system_prompt else default_system_prompt(language)

    user_prompt = (
        f"Answer language: {language_label(language)}\n\n"
        f"Context:\n{context}\n\n"
        f"User question:\n{question}"
    )

    return [
        {"role": "system", "content": final_system_prompt},
        {"role": "user", "content": user_prompt},
    ]


def answer_question(
    question: str,
    language: Optional[str],
    system_prompt: Optional[str] = None,
) -> Tuple[str, List[SourceItem]]:
    language = normalize_language(language or detect_document_language())
    sources = search_context(question)
    if not sources:
        return no_context_answer(language), []

    messages = build_prompt(question, sources, language, system_prompt)
    return ollama_chat(messages), public_sources(sources)
