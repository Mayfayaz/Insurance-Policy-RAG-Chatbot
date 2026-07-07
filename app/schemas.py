from pydantic import BaseModel
from typing import List, Optional


class ChatRequest(BaseModel):
    question: str
    top_k: int = 5


class SourceChunk(BaseModel):
    source: str
    page: Optional[int] = None
    excerpt: str


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: List[SourceChunk]


class UploadResponse(BaseModel):
    filename: str
    chunks_added: int
    message: str
