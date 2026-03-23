from dataclasses import dataclass
from typing import Any


@dataclass
class ChunkRecord:
    chunk_id: str
    document_title: str
    text: str
    metadata: dict[str, Any]


@dataclass
class RetrievalResult:
    chunk_id: str
    document_title: str
    text: str
    score: float
    source: str
