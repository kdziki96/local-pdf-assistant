from pathlib import Path
from typing import Iterable, List

from pypdf import PdfReader

from pdf_rag.core.config import CHUNK_OVERLAP, CHUNK_SIZE, PDF_DIR
from pdf_rag.core.schemas import DocumentChunk
from pdf_rag.parsing.text_utils import chunk_text, normalize_whitespace


def iter_pdf_files(directory: Path) -> Iterable[Path]:
    if not directory.exists():
        directory.mkdir(parents=True, exist_ok=True)
    yield from sorted(directory.rglob("*.pdf"))


def pdf_display_name(pdf_path: Path) -> str:
    try:
        return pdf_path.resolve().relative_to(PDF_DIR.resolve()).as_posix()
    except ValueError:
        return pdf_path.name


def extract_page_text(page) -> str:
    raw_text = page.extract_text() or ""
    return normalize_whitespace(raw_text)


def extract_chunks_from_pdf(pdf_path: Path) -> List[DocumentChunk]:
    reader = PdfReader(str(pdf_path))
    chunks: List[DocumentChunk] = []
    file_name = pdf_display_name(pdf_path)

    for page_idx, page in enumerate(reader.pages):
        clean_text = extract_page_text(page)
        if not clean_text:
            continue

        for chunk_idx, part in enumerate(chunk_text(clean_text, CHUNK_SIZE, CHUNK_OVERLAP)):
            chunks.append(
                DocumentChunk(
                    file_name=file_name,
                    page=page_idx + 1,
                    text_raw=part,
                    text_normalized=part,
                )
            )

    return chunks
