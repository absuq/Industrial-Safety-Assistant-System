from __future__ import annotations

import time
from typing import Any

import numpy as np

from config import Config

try:
    from pymilvus import Collection, CollectionSchema, DataType, FieldSchema, connections, utility
except Exception:
    Collection = None
    CollectionSchema = None
    DataType = None
    FieldSchema = None
    connections = None
    utility = None


class InMemoryVectorStore:
    def __init__(self):
        self.records: list[dict[str, Any]] = []

    def insert(self, items: list[dict[str, Any]]) -> None:
        self.records.extend(items)

    def list_documents(self) -> list[dict[str, Any]]:
        return [
            {
                "chunk_id": item["chunk_id"],
                "document_title": item["document_title"],
                "text": item["text"],
                "vector": item.get("vector"),
            }
            for item in self.records
        ]

    def reset(self) -> None:
        self.records = []

    def search(self, query_vector: list[float], top_k: int) -> list[dict[str, Any]]:
        query = np.array(query_vector, dtype=np.float32)
        scored = []
        for item in self.records:
            vector = np.array(item["vector"], dtype=np.float32)
            score = float(np.dot(query, vector))
            scored.append({**item, "score": score})
        scored.sort(key=lambda item: item["score"], reverse=True)
        return scored[:top_k]


class MilvusVectorStore:
    def __init__(self, dimension: int):
        self.dimension = dimension
        self.collection_name = Config.MILVUS_COLLECTION
        self.enabled = False
        self.collection = None
        self._connect()

    def _connect(self) -> None:
        if connections is None:
            return

        connect_kwargs = {"alias": "default", "uri": Config.MILVUS_URI}
        if Config.MILVUS_TOKEN:
            connect_kwargs["token"] = Config.MILVUS_TOKEN

        for attempt in range(Config.MILVUS_CONNECT_RETRIES):
            try:
                connections.connect(**connect_kwargs)
                self._prepare_collection()
                self.enabled = True
                return
            except Exception:
                self.enabled = False
                if attempt < Config.MILVUS_CONNECT_RETRIES - 1:
                    time.sleep(Config.MILVUS_CONNECT_RETRY_INTERVAL)

    def _prepare_collection(self) -> None:
        if utility.has_collection(self.collection_name):
            self.collection = Collection(self.collection_name)
            self.collection.load()
            return

        fields = [
            FieldSchema(name="chunk_id", dtype=DataType.VARCHAR, max_length=128, is_primary=True),
            FieldSchema(name="document_title", dtype=DataType.VARCHAR, max_length=512),
            FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=4096),
            FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=self.dimension),
        ]
        schema = CollectionSchema(fields=fields, description="safety qa demo")
        self.collection = Collection(name=self.collection_name, schema=schema)
        index_params = {"index_type": "IVF_FLAT", "metric_type": "IP", "params": {"nlist": 128}}
        self.collection.create_index(field_name="vector", index_params=index_params)
        self.collection.load()

    def insert(self, items: list[dict[str, Any]]) -> None:
        if not self.enabled:
            return
        entities = [
            [item["chunk_id"] for item in items],
            [item["document_title"] for item in items],
            [item["text"] for item in items],
            [item["vector"] for item in items],
        ]
        self.collection.insert(entities)
        self.collection.flush()

    def search(self, query_vector: list[float], top_k: int) -> list[dict[str, Any]]:
        if not self.enabled:
            return []

        results = self.collection.search(
            data=[query_vector],
            anns_field="vector",
            limit=top_k,
            output_fields=["chunk_id", "document_title", "text"],
            param={"metric_type": "IP", "params": {"nprobe": 10}},
        )
        items = []
        for hit in results[0]:
            entity = hit.entity
            items.append(
                {
                    "chunk_id": entity.get("chunk_id"),
                    "document_title": entity.get("document_title"),
                    "text": entity.get("text"),
                    "score": float(hit.score),
                }
            )
        return items

    def list_documents(self) -> list[dict[str, Any]]:
        if not self.enabled or self.collection is None:
            return []

        self.collection.load()
        rows = self.collection.query(
            expr='chunk_id != ""',
            output_fields=["chunk_id", "document_title", "text"],
            limit=Config.MAX_LIST_LIMIT,
        )
        return [
            {
                "chunk_id": row["chunk_id"],
                "document_title": row["document_title"],
                "text": row["text"],
            }
            for row in rows
        ]

    def reset(self) -> None:
        if not self.enabled:
            return
        if utility.has_collection(self.collection_name):
            utility.drop_collection(self.collection_name)
        self.collection = None
        self._prepare_collection()


class VectorStore:
    def __init__(self, dimension: int):
        self.memory_store = InMemoryVectorStore()
        self.milvus_store = MilvusVectorStore(dimension=dimension)
        if Config.VECTOR_BACKEND == "milvus":
            self.primary = self.milvus_store if self.milvus_store.enabled else self.memory_store
        elif Config.VECTOR_BACKEND == "memory":
            self.primary = self.memory_store
        else:
            self.primary = self.milvus_store if self.milvus_store.enabled else self.memory_store
        self.backend_name = "milvus" if self.primary is self.milvus_store else "memory"

    def insert(self, items: list[dict[str, Any]]) -> None:
        self.memory_store.insert(items)
        if self.milvus_store.enabled:
            self.milvus_store.insert(items)

    def search(self, query_vector: list[float], top_k: int) -> list[dict[str, Any]]:
        return self.primary.search(query_vector, top_k)

    def list_documents(self) -> list[dict[str, Any]]:
        if self.milvus_store.enabled:
            rows = self.milvus_store.list_documents()
            if rows:
                return rows
        return self.memory_store.list_documents()

    def reset(self) -> None:
        self.memory_store.reset()
        if self.milvus_store.enabled:
            self.milvus_store.reset()

    def stats(self) -> dict[str, Any]:
        documents = self.list_documents()
        return {
            "backend": self.backend_name,
            "milvus_enabled": self.milvus_store.enabled,
            "collection_name": Config.MILVUS_COLLECTION,
            "document_count": len(documents),
        }
