# Industrial Safety Assistant System

An industrial safety knowledge QA assistant built around `Milvus`, `RAG`, and `Flask`.

## Overview

This project provides a runnable demo for industrial safety knowledge retrieval and question answering. It covers document preprocessing, chunking, embedding, vector storage, hybrid retrieval, prompt assembly, and a lightweight API/CLI layer for end-to-end testing.

## Highlights

- `Milvus` vector storage with `BM25` hybrid retrieval
- step-by-step CLI for ingest, search, ask, and reset
- Flask API for integration and testing
- WSL-based Milvus deployment with fixed local access on `127.0.0.1:19530`
- ready for future integration with `BGE-M3`, `LoRA`, `Qwen2.5`, and `vLLM`

## Quick Start

```powershell
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py milvus-up
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py ingest-sample
& "D:\Program Files\Anaconda3\envs\qwen2.5\python.exe" cli.py ask --query "受限空间作业前需要检测什么"
```

## Project Structure

```text
app.py                Flask API entry
cli.py                CLI entry
config.py             Runtime configuration
demo_data/            Sample knowledge documents
src/components/       Preprocess, chunk, embed, retrieve, generate
src/services/         Demo orchestration
READMECN.md           Chinese operation manual
```

## CLI

- `milvus-up` starts the stack under WSL
- `milvus-status` checks the stack
- `milvus-down` stops the stack
- `status` shows app runtime state
- `ingest-sample` loads built-in documents
- `ingest-text` ingests custom text
- `ingest-file` ingests a local file
- `search` runs retrieval only
- `ask` runs the full QA flow
- `reset-kb` clears the knowledge base

## API

- `GET /health`
- `GET /api/status`
- `POST /api/ingest/sample`
- `POST /api/ingest/text`
- `POST /api/reset`
- `POST /api/ask`

## Manual

See [READMECN.md](READMECN.md) for the Chinese operating guide and system steps.
