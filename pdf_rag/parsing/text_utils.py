import hashlib
import re
import uuid
from typing import List


def normalize_whitespace(text: str) -> str:
    text = text.replace("\x00", " ")
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def chunk_text(text: str, chunk_size: int, overlap: int) -> List[str]:
    if not text:
        return []
    if overlap >= chunk_size:
        raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE")

    chunks: List[str] = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = min(start + chunk_size, text_len)
        chunk = text[start:end]

        if end < text_len:
            last_break = max(
                chunk.rfind("\n\n"),
                chunk.rfind(". "),
                chunk.rfind("? "),
                chunk.rfind("! "),
            )
            if last_break > int(chunk_size * 0.6):
                end = start + last_break + 1
                chunk = text[start:end]

        cleaned = normalize_whitespace(chunk)
        if cleaned:
            chunks.append(cleaned)

        if end >= text_len:
            break
        start = max(end - overlap, start + 1)

    return chunks


def point_id(
    file_name: str,
    page: int,
    text: str,
) -> str:
    raw = hashlib.sha1(f"{file_name}|{page}|{text}".encode("utf-8")).hexdigest()
    return str(uuid.uuid5(uuid.NAMESPACE_URL, raw))
