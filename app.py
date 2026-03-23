from flask import Flask, jsonify, request

from config import Config
from src.bootstrap import create_demo_service


app = Flask(__name__)
service = create_demo_service()


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": service.status()})


@app.get("/api/status")
def status():
    return jsonify(service.status())


@app.post("/api/ingest/sample")
def ingest_sample():
    count = service.ingest_sample_documents()
    return jsonify({"message": "sample documents ingested", "count": count})


@app.post("/api/ingest/text")
def ingest_text():
    payload = request.get_json(silent=True) or {}
    title = payload.get("title", "untitled")
    content = payload.get("content", "")
    if not content.strip():
        return jsonify({"error": "content is required"}), 400

    count = service.ingest_text(title=title, content=content)
    return jsonify({"message": "document ingested", "chunks": count})


@app.post("/api/reset")
def reset():
    return jsonify({"message": "knowledge base reset", "status": service.reset_knowledge_base()})


@app.post("/api/ask")
def ask():
    payload = request.get_json(silent=True) or {}
    query = payload.get("query", "").strip()
    if not query:
        return jsonify({"error": "query is required"}), 400

    result = service.answer(query)
    return jsonify(result)


if __name__ == "__main__":
    app.run(host=Config.APP_HOST, port=Config.APP_PORT, debug=Config.DEBUG)
