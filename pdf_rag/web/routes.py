from typing import Any, Dict

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from pdf_rag.core.config import (
    OLLAMA_CHAT_MODEL,
    OLLAMA_EMBED_MODEL,
    PDF_DIR,
    QDRANT_COLLECTION,
    QDRANT_PATH,
    QDRANT_URL,
)
from pdf_rag.core.schemas import AskRequest, AskResponse, IndexResponse
from pdf_rag.services.language_detection import (
    clear_document_language_cache,
    detect_document_language,
    detected_language_label,
)
from pdf_rag.services.documents import list_pdf_names, open_pdf_dir
from pdf_rag.services.language_config import supported_languages
from pdf_rag.services.prompt_store import get_prompt, prompt_payload, reset_prompt, set_prompt
from pdf_rag.services.rag import answer_question, index_documents
from pdf_rag.services.vector_store import count_indexed_chunks, reset_collection
from pdf_rag.web.ui import UI_HTML


router = APIRouter()


class PromptSaveRequest(BaseModel):
    language: str
    prompt: str = Field(..., min_length=1)


@router.get("/", response_class=HTMLResponse)
def ui() -> HTMLResponse:
    return HTMLResponse(UI_HTML)


@router.get("/health")
def health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "pdf_dir": str(PDF_DIR.resolve()),
        "qdrant_mode": "server" if QDRANT_URL else "local",
        "qdrant_location": QDRANT_URL or str(QDRANT_PATH.resolve()),
        "collection": QDRANT_COLLECTION,
        "chat_model": OLLAMA_CHAT_MODEL,
        "embed_model": OLLAMA_EMBED_MODEL,
    }


@router.get("/status")
def status() -> Dict[str, Any]:
    document_language = detect_document_language()
    return {
        **health(),
        "pdf_files": list_pdf_names(),
        "indexed_chunks": count_indexed_chunks(),
        "document_language": document_language,
        "document_language_name": detected_language_label(),
    }


@router.get("/prompts")
def prompts() -> Dict[str, Any]:
    language = detect_document_language()
    return {
        "languages": supported_languages(),
        "active": prompt_payload(language),
    }


@router.post("/prompts")
def save_prompt(request: PromptSaveRequest) -> Dict[str, Any]:
    set_prompt(request.language, request.prompt)
    return prompt_payload(request.language)


@router.delete("/prompts/{language}")
def delete_prompt(language: str) -> Dict[str, Any]:
    reset_prompt(language)
    return prompt_payload(language)


@router.post("/open-docs-folder")
def open_docs_folder() -> Dict[str, str]:
    try:
        directory = open_pdf_dir()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "status": "ok",
        "path": str(directory),
    }


@router.post("/index", response_model=IndexResponse)
def index_route() -> IndexResponse:
    try:
        indexed_files, indexed_chunks = index_documents()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return IndexResponse(
        indexed_files=indexed_files,
        indexed_chunks=indexed_chunks,
        collection=QDRANT_COLLECTION,
    )


@router.post("/reset")
def reset_route() -> Dict[str, Any]:
    try:
        reset_collection()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "status": "ok",
        "collection": QDRANT_COLLECTION,
        "indexed_chunks": 0,
    }


@router.post("/rebuild", response_model=IndexResponse)
def rebuild_route() -> IndexResponse:
    try:
        reset_collection()
        clear_document_language_cache()
        indexed_files, indexed_chunks = index_documents()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return IndexResponse(
        indexed_files=indexed_files,
        indexed_chunks=indexed_chunks,
        collection=QDRANT_COLLECTION,
    )


@router.post("/ask", response_model=AskResponse)
def ask_route(request: AskRequest) -> AskResponse:
    try:
        language = request.language or detect_document_language()
        answer, sources = answer_question(
            request.question,
            language,
            request.system_prompt or get_prompt(language),
        )
        return AskResponse(answer=answer, sources=sources)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
