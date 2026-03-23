from __future__ import annotations

import uuid
from pathlib import Path

from demo_data.safety_docs import SAMPLE_DOCUMENTS
from src.components.chunker import MarkdownChunker
from src.components.embeddings import EmbeddingService
from src.components.generator import AnswerGenerator
from src.components.preprocess import DocumentPreprocessor
from src.components.retriever import HybridRetriever
from src.components.router import QueryRouter
from src.components.vector_store import VectorStore


class DemoQAService:
    def __init__(self):
        self.preprocessor = DocumentPreprocessor()
        self.chunker = MarkdownChunker()
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore(dimension=self.embedding_service.dimension)
        self.retriever = HybridRetriever(self.embedding_service, self.vector_store)
        self.router = QueryRouter()
        self.generator = AnswerGenerator()
        self._hydrate_retriever()

    def _hydrate_retriever(self) -> None:
        existing = self.vector_store.list_documents()
        if existing:
            self.retriever.load_documents(existing)

    def ingest_sample_documents(self) -> int:
        total = 0
        for doc in SAMPLE_DOCUMENTS:
            total += self.ingest_text(title=doc["title"], content=doc["content"])
        return total

    def preprocess_text(self, content: str) -> str:
        return self.preprocessor.clean(content)

    def chunk_text(self, content: str) -> list[str]:
        return self.chunker.split(self.preprocess_text(content))

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return self.embedding_service.encode(texts)

    def ingest_file(self, path: str, title: str | None = None) -> int:
        file_path = Path(path)
        content = file_path.read_text(encoding="utf-8")
        return self.ingest_text(title=title or file_path.stem, content=content)

    def ingest_text(self, title: str, content: str) -> int:
        chunks = self.chunk_text(content)
        vectors = self.embedding_service.encode(chunks)

        items = []
        for idx, (chunk, vector) in enumerate(zip(chunks, vectors)):
            items.append(
                {
                    "chunk_id": f"{title}-{idx}-{uuid.uuid4().hex[:8]}",
                    "document_title": title,
                    "text": chunk,
                    "vector": vector,
                }
            )

        self.vector_store.insert(items)
        self.retriever.add_documents(items)
        return len(items)

    def retrieve(self, query: str) -> list[dict]:
        return self.retriever.retrieve(query)

    def status(self) -> dict:
        return {
            "vector_store": self.vector_store.stats(),
            "embedding_backend": self.embedding_service.backend,
            "embedding_dimension": self.embedding_service.dimension,
            "generation_backend": self.generator.backend,
        }

    def reset_knowledge_base(self) -> dict:
        self.vector_store.reset()
        self.retriever.load_documents([])
        return self.status()

    def answer(self, query: str) -> dict:
        route_result = self.router.route(query)
        if route_result["route"] == "high_frequency":
            return {
                "route": "high_frequency",
                "query": query,
                "answer": route_result["cached_answer"],
                "contexts": [],
            }

        if route_result["route"] == "general":
            return {
                "route": "general",
                "query": query,
                "answer": "这是基础 Demo，通识类问题当前仅预留 WebSearch 扩展点，建议接入搜索服务后再补全。",
                "contexts": [],
            }

        contexts = self.retriever.retrieve(query)
        service_type = route_result.get("service_type", "simple")
        generation = self.generator.generate(query, contexts, service_type=service_type)
        return {
            "route": "service",
            "query": query,
            "service_type": service_type,
            "answer": generation["answer"],
            "prompt": generation["prompt"],
            "contexts": contexts,
        }
