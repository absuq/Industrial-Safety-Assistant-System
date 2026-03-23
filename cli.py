from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from src.bootstrap import create_demo_service


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="安全知识问答系统基础 Demo CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("status", help="查看当前系统状态")
    subparsers.add_parser("ingest-sample", help="导入内置样例文档")
    subparsers.add_parser("reset-kb", help="清空当前知识库")
    subparsers.add_parser("milvus-up", help="启动 WSL 中的 Milvus 并保持常驻")
    subparsers.add_parser("milvus-down", help="停止 WSL 中的 Milvus")
    subparsers.add_parser("milvus-status", help="查看 WSL 中的 Milvus 状态")

    preprocess = subparsers.add_parser("preprocess", help="执行文本预处理")
    preprocess.add_argument("--file", help="待处理文件路径")
    preprocess.add_argument("--text", help="待处理文本内容")
    preprocess.add_argument("--output", help="输出文件路径")

    chunk = subparsers.add_parser("chunk", help="执行分块")
    chunk.add_argument("--file", help="输入文件路径")
    chunk.add_argument("--text", help="输入文本内容")

    embed = subparsers.add_parser("embed", help="执行向量化")
    embed.add_argument("--file", help="输入文件路径")
    embed.add_argument("--text", help="输入文本内容")

    ingest_text = subparsers.add_parser("ingest-text", help="导入文本到知识库")
    ingest_text.add_argument("--title", required=True, help="文档标题")
    ingest_text.add_argument("--content", required=True, help="文档正文")

    ingest_file = subparsers.add_parser("ingest-file", help="导入本地文本或 Markdown 文件")
    ingest_file.add_argument("--file", required=True, help="文件路径")
    ingest_file.add_argument("--title", help="自定义标题，不传则取文件名")

    search = subparsers.add_parser("search", help="仅执行检索")
    search.add_argument("--query", required=True, help="用户查询")

    ask = subparsers.add_parser("ask", help="执行完整问答流程")
    ask.add_argument("--query", required=True, help="用户查询")

    serve = subparsers.add_parser("serve", help="启动 Flask API")
    serve.add_argument("--host", default=None, help="监听地址")
    serve.add_argument("--port", type=int, default=None, help="监听端口")
    return parser


def load_text(file: str | None, text: str | None) -> str:
    if text:
        return text
    if file:
        return Path(file).read_text(encoding="utf-8")
    raise ValueError("必须提供 --file 或 --text")


def dump(data) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def run_wsl(command: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["wsl", "-d", "Ubuntu-24.04", "-u", "root", "--", "bash", "-lc", command],
        check=check,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )


def start_milvus() -> dict:
    run_wsl("systemctl start docker", check=False)
    run_wsl("systemctl start milvus-compose.service", check=False)
    status = run_wsl(
        "systemctl is-active docker; systemctl is-active milvus-compose.service; "
        "cd /opt/milvus-compose && docker compose ps",
        check=False,
    )
    return {
        "message": "milvus started",
        "status": status.stdout.strip() or status.stderr.strip(),
    }


def stop_milvus() -> dict:
    status = run_wsl("systemctl stop milvus-compose.service", check=False)
    stdout = (status.stdout or "").strip()
    stderr = (status.stderr or "").strip()
    return {"message": "milvus stopped", "status": stdout or stderr}


def milvus_status() -> dict:
    result = run_wsl(
        "systemctl is-active docker; systemctl is-active milvus-compose.service; "
        "cd /opt/milvus-compose && docker compose ps",
        check=False,
    )
    return {"status": result.stdout.strip() or result.stderr.strip()}


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "milvus-up":
        dump(start_milvus())
        return

    if args.command == "milvus-down":
        dump(stop_milvus())
        return

    if args.command == "milvus-status":
        dump(milvus_status())
        return

    service = create_demo_service()

    if args.command == "status":
        dump(service.status())
        return

    if args.command == "ingest-sample":
        dump({"message": "sample documents ingested", "chunks": service.ingest_sample_documents()})
        return

    if args.command == "reset-kb":
        dump({"message": "knowledge base reset", "status": service.reset_knowledge_base()})
        return

    if args.command == "preprocess":
        text = load_text(args.file, args.text)
        cleaned = service.preprocess_text(text)
        if args.output:
            Path(args.output).write_text(cleaned, encoding="utf-8")
            dump({"message": "preprocess completed", "output": str(Path(args.output).resolve())})
        else:
            print(cleaned)
        return

    if args.command == "chunk":
        text = load_text(args.file, args.text)
        dump({"chunks": service.chunk_text(text)})
        return

    if args.command == "embed":
        text = load_text(args.file, args.text)
        chunks = service.chunk_text(text)
        vectors = service.embed_texts(chunks)
        preview = [vector[:8] for vector in vectors[:3]]
        dump({"chunk_count": len(chunks), "embedding_dimension": service.embedding_service.dimension, "vector_preview": preview})
        return

    if args.command == "ingest-text":
        dump({"message": "document ingested", "chunks": service.ingest_text(args.title, args.content)})
        return

    if args.command == "ingest-file":
        dump({"message": "file ingested", "chunks": service.ingest_file(args.file, title=args.title)})
        return

    if args.command == "search":
        dump({"query": args.query, "contexts": service.retrieve(args.query)})
        return

    if args.command == "ask":
        dump(service.answer(args.query))
        return

    if args.command == "serve":
        from app import app

        host = args.host or app.config.get("HOST") or "127.0.0.1"
        port = args.port or 5000
        app.run(host=host, port=port, debug=False)
        return


if __name__ == "__main__":
    main()
