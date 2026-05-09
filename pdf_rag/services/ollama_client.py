from typing import Dict, List

import requests

from pdf_rag.core.config import OLLAMA_BASE_URL, OLLAMA_CHAT_MODEL, OLLAMA_EMBED_MODEL, REQUEST_TIMEOUT


def ollama_embed(texts: List[str]) -> List[List[float]]:
    response = requests.post(
        f"{OLLAMA_BASE_URL}/api/embed",
        json={"model": OLLAMA_EMBED_MODEL, "input": texts},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    data = response.json()
    embeddings = data.get("embeddings")
    if not embeddings:
        raise RuntimeError(f"Keine Embeddings von Ollama erhalten: {data}")
    return embeddings


def ollama_chat(messages: List[Dict[str, str]]) -> str:
    response = requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json={
            "model": OLLAMA_CHAT_MODEL,
            "messages": messages,
            "stream": False,
        },
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    data = response.json()
    message = data.get("message", {})
    content = message.get("content")
    if not content:
        raise RuntimeError(f"Kein Chat-Inhalt von Ollama erhalten: {data}")
    return content.strip()
