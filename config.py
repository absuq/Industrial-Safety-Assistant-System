import os


class Config:
    APP_HOST = os.getenv("APP_HOST", "127.0.0.1")
    APP_PORT = int(os.getenv("APP_PORT", "5000"))
    DEBUG = os.getenv("DEBUG", "true").lower() == "true"

    VECTOR_BACKEND = os.getenv("VECTOR_BACKEND", "auto")
    MILVUS_URI = os.getenv("MILVUS_URI", "http://127.0.0.1:19530")
    MILVUS_COLLECTION = os.getenv("MILVUS_COLLECTION", "safety_qa_demo")
    MILVUS_TOKEN = os.getenv("MILVUS_TOKEN", "")
    MILVUS_CONNECT_RETRIES = int(os.getenv("MILVUS_CONNECT_RETRIES", "8"))
    MILVUS_CONNECT_RETRY_INTERVAL = float(os.getenv("MILVUS_CONNECT_RETRY_INTERVAL", "2"))

    EMBEDDING_BACKEND = os.getenv("EMBEDDING_BACKEND", "simple")
    EMBEDDING_MODEL_NAME = os.getenv(
        "EMBEDDING_MODEL_NAME",
        "BAAI/bge-small-zh-v1.5",
    )
    EMBEDDING_DIMENSION = int(os.getenv("EMBEDDING_DIMENSION", "256"))

    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "220"))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "40"))
    TOP_K = int(os.getenv("TOP_K", "5"))
    CACHE_TOP_N = int(os.getenv("CACHE_TOP_N", "20"))
    SEARCH_NPROBE = int(os.getenv("SEARCH_NPROBE", "10"))
    MAX_LIST_LIMIT = int(os.getenv("MAX_LIST_LIMIT", "2000"))

    GENERATION_BACKEND = os.getenv("GENERATION_BACKEND", "mock")
