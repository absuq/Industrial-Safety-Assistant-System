from __future__ import annotations

from collections import defaultdict

from rank_bm25 import BM25Okapi

from config import Config


class HybridRetriever:
    def __init__(self, embedding_service, vector_store):
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        self.documents: list[dict] = []
        self.tokenized_corpus: list[list[str]] = []
        self.bm25 = None

    def add_documents(self, items: list[dict]) -> None:
        self.documents.extend(items)
        self._rebuild()

    def load_documents(self, items: list[dict]) -> None:
        self.documents = list(items)
        self._rebuild()

    def _rebuild(self) -> None:
        self.tokenized_corpus = [self._tokenize(item["text"]) for item in self.documents]
        if self.tokenized_corpus:
            self.bm25 = BM25Okapi(self.tokenized_corpus)
        else:
            self.bm25 = None

    def retrieve(self, query: str, top_k: int = Config.TOP_K) -> list[dict]:
        merged: dict[str, dict] = defaultdict(dict)

        query_vector = self.embedding_service.encode([query])[0]
        for item in self.vector_store.search(query_vector, top_k=top_k):
            merged[item["chunk_id"]] = {
                "chunk_id": item["chunk_id"],
                "document_title": item["document_title"],
                "text": item["text"],
                "vector_score": item["score"],
                "bm25_score": 0.0,
            }

        if self.bm25 is not None:
            scores = self.bm25.get_scores(self._tokenize(query))
            indexed = sorted(enumerate(scores), key=lambda pair: pair[1], reverse=True)[:top_k]
            for idx, score in indexed:
                item = self.documents[idx]
                existing = merged.get(item["chunk_id"], {})
                merged[item["chunk_id"]] = {
                    "chunk_id": item["chunk_id"],
                    "document_title": item["document_title"],
                    "text": item["text"],
                    "vector_score": existing.get("vector_score", 0.0),
                    "bm25_score": float(score),
                }

        reranked = list(merged.values())
        reranked.sort(key=self._rerank_score, reverse=True)
        for item in reranked:
            item["rerank_score"] = self._rerank_score(item)
        return reranked[:top_k]

    def _rerank_score(self, item: dict) -> float:
        return item["vector_score"] * 0.65 + item["bm25_score"] * 0.35

    def _tokenize(self, text: str) -> list[str]:
        compact = text.replace("\n", " ").strip().lower()
        if " " in compact:
            return [token for token in compact.split(" ") if token]
        return [char for char in compact if char.strip()]
