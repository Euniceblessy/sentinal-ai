import time
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .db import init_db, connection
from .schemas import ChatRequest, ChatResponse
from .documents import ingest_pdf
from .agent import answer_message
from .retrieval import hybrid_search, delete_document
from .config import MAX_UPLOAD_MB

app = FastAPI(title="SENTINAL AI API", version="1.0.0",
              description="Local-first agentic RAG knowledge assistant.")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8501"],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok", "service": "sentinal-ai-api"}

@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported.")
    data = await file.read()
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"File exceeds {MAX_UPLOAD_MB} MB.")
    try:
        return ingest_pdf(file.filename, data)
    except Exception as exc:
        raise HTTPException(400, str(exc))

@app.get("/documents")
def list_documents():
    with connection() as db:
        rows = db.execute("SELECT * FROM documents ORDER BY created_at DESC").fetchall()
    return [dict(r) for r in rows]

@app.delete("/documents/{document_id}")
def remove_document(document_id: str):
    delete_document(document_id)
    return {"deleted": document_id}

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    started = time.perf_counter()
    try:
        with connection() as db:
            db.execute("INSERT INTO messages(session_id, role, content) VALUES (?, 'user', ?)",
                       (req.session_id, req.message))
        answer, sources, tool = answer_message(req.session_id, req.message)
        with connection() as db:
            db.execute("INSERT INTO messages(session_id, role, content) VALUES (?, 'assistant', ?)",
                       (req.session_id, answer))
        elapsed = (time.perf_counter() - started) * 1000
        with connection() as db:
            db.execute("INSERT INTO request_metrics(elapsed_ms, success) VALUES (?, 1)", (elapsed,))
        return ChatResponse(answer=answer, sources=[
            {"filename": s["filename"], "page": s["page"], "excerpt": s["text"][:240]}
            for s in sources
        ], tool_used=tool, elapsed_ms=round(elapsed, 2))
    except Exception as exc:
        elapsed = (time.perf_counter() - started) * 1000
        with connection() as db:
            db.execute("INSERT INTO request_metrics(elapsed_ms, success) VALUES (?, 0)", (elapsed,))
        raise HTTPException(502, f"Request failed: {exc}")

@app.get("/history/{session_id}")
def history(session_id: str):
    with connection() as db:
        rows = db.execute("SELECT role, content, created_at FROM messages WHERE session_id=? ORDER BY id",
                          (session_id,)).fetchall()
    return [dict(r) for r in rows]

@app.delete("/history/{session_id}")
def clear_history(session_id: str):
    with connection() as db:
        db.execute("DELETE FROM messages WHERE session_id=?", (session_id,))
    return {"cleared": session_id}

@app.get("/search")
def search(q: str, k: int = 5):
    return hybrid_search(q, max(1, min(k, 20)))

@app.get("/metrics")
def metrics():
    with connection() as db:
        rows = db.execute("SELECT elapsed_ms, success FROM request_metrics").fetchall()
    values = sorted(r["elapsed_ms"] for r in rows)
    def percentile(p):
        if not values: return None
        return round(values[min(len(values)-1, int((len(values)-1)*p))], 2)
    return {"requests": len(rows), "success_rate": round(sum(r["success"] for r in rows)/len(rows), 3) if rows else None,
            "p50_ms": percentile(.50), "p95_ms": percentile(.95)}
