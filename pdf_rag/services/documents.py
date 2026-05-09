import subprocess
from pathlib import Path
from typing import List

from pdf_rag.core.config import PDF_DIR
from pdf_rag.parsing.pdf_parser import iter_pdf_files


def ensure_pdf_dir() -> Path:
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    return PDF_DIR


def list_pdf_names() -> List[str]:
    ensure_pdf_dir()
    return [
        path.resolve().relative_to(PDF_DIR.resolve()).as_posix()
        for path in iter_pdf_files(PDF_DIR)
    ]


def open_pdf_dir() -> Path:
    directory = ensure_pdf_dir().resolve()
    subprocess.Popen(["explorer", str(directory)])
    return directory
