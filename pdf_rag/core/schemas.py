from dataclasses import dataclass
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(..., min_length=2)
    language: Optional[Literal["de", "pl", "en"]] = None
    system_prompt: Optional[str] = None


class SourceItem(BaseModel):
    file_name: str
    page: int
    score: float
    vector_score: float
    keyword_score: float


@dataclass
class RetrievedSource:
    file_name: str
    page: int
    score: float
    vector_score: float
    keyword_score: float
    text: str


class AskResponse(BaseModel):
    answer: str
    sources: List[SourceItem]


class IndexResponse(BaseModel):
    indexed_files: int
    indexed_chunks: int
    collection: str


@dataclass
class DocumentChunk:
    file_name: str
    page: int
    text_raw: str
    text_normalized: str
