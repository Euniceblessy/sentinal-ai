# SENTINAL AI — Local-first Agentic RAG Knowledge Assistant

**Your Knowledge. Your Intelligence.**

SENTINAL AI lets you upload text-based PDFs, ask questions grounded in their contents, see page-level source references, retain conversation history, and use a restricted calculator tool. It is designed to run locally with free/open-source components.

## MVP capabilities
- PDF text extraction and page-aware chunking
- Sentence-Transformer embeddings stored in persistent ChromaDB
- Hybrid semantic + BM25 retrieval using reciprocal-rank fusion
- Local answer generation through Ollama
- Source excerpts and page references
- Persistent chat history in SQLite
- Restricted arithmetic calculator (no arbitrary code execution)
- Basic request latency, p50/p95 and success-rate metrics
- Docker Compose and GitHub Actions tests

## Requirements
- Windows 10/11, macOS or Linux
- Docker Desktop (or Docker Engine + Compose)
- Internet for initial image/model downloads
- Recommended: 16 GB RAM; 8 GB may work with a smaller model and patience
- Storage: allow several GB for Docker images, model and embedding cache

This project has no paid API dependency. Internet/data, electricity, and hardware are not literally cost-free. Model and library licenses still apply. Public hosting is not included: the app is local by default.

## Start with Docker (recommended)
1. Install Docker Desktop and start it.
2. Extract this repository and open a terminal in its root.
3. Copy `.env.example` to `.env` (optional; defaults work).
4. Build and start services:

   ```bash
   docker compose up --build -d
   ```

5. Download the local model into Ollama:

   ```bash
   docker compose exec ollama ollama pull qwen2.5:3b
   ```

6. Open:
   - UI: http://localhost:8501
   - API docs: http://localhost:8000/docs
   - Health: http://localhost:8000/health

The first startup downloads Python packages and the embedding model. Keep the API container running while this completes. If your machine cannot run `qwen2.5:3b`, change `OLLAMA_MODEL` in `.env` to a smaller compatible model available in Ollama, then restart the API.

## Run without Docker (developer mode)
Install Python 3.11, install Ollama, then:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5:3b
```

Terminal 1:
```bash
# Windows PowerShell:
$env:OLLAMA_URL="http://localhost:11434"
# macOS/Linux:
export OLLAMA_URL="http://localhost:11434"
uvicorn backend.main:app --reload
```

Terminal 2:
```bash
streamlit run frontend/app.py
```

## Use it
1. Upload a text-based PDF in the sidebar and select **Index PDF**.
2. Ask questions about the uploaded document.
3. Expand **Sources** to inspect filenames, pages and evidence excerpts.
4. Try `calculate 18 * (4 + 2)` to test the calculator.
5. Use **New conversation** for a fresh session; **Clear saved conversation** deletes the current session history.

Scanned/image-only PDFs are not OCR'd in this MVP. Password-protected or malformed PDFs may fail. Answers can still be wrong: verify important information against the cited page.

## API
- `GET /health`
- `POST /documents/upload` (multipart field `file`)
- `GET /documents`
- `DELETE /documents/{document_id}`
- `POST /chat` with `{"session_id":"demo","message":"What is this document about?"}`
- `GET /history/{session_id}`
- `DELETE /history/{session_id}`
- `GET /search?q=your%20query&k=5`
- `GET /metrics`

## Tests
```bash
pytest -q
```

## Benchmarking honestly
Create a small dataset with questions, expected answer facts, and the page(s) containing evidence. Compare:
1. semantic retrieval only,
2. BM25 only,
3. hybrid retrieval.

Record Recall@5 and citation correctness, and report measured p50/p95 from `/metrics`. Do not claim a score until you run the experiment. The included metrics endpoint measures request latency and success rate; it does not claim answer faithfulness automatically.

## Troubleshooting
- **Model not found:** run `docker compose exec ollama ollama pull qwen2.5:3b`.
- **Ollama not ready:** wait, then retry; check `docker compose logs ollama`.
- **Slow first request:** the embedding model may be downloading or initializing.
- **Out of memory:** stop other applications and use a smaller Ollama model. A smaller quantized model may still be slow on CPU.
- **PDF returns no text:** it may be scanned; OCR is not included.
- **Port busy:** change the host side of the port mapping in `docker-compose.yml`.

## Project structure
```text
sentinal-ai/
├── backend/
│   ├── agent.py
│   ├── config.py
│   ├── db.py
│   ├── documents.py
│   ├── llm.py
│   ├── main.py
│   ├── retrieval.py
│   └── schemas.py
├── frontend/app.py
├── tests/
├── .github/workflows/ci.yml
├── Dockerfile.api
├── Dockerfile.frontend
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Security and deployment boundary
This is a portfolio MVP, not a hardened public multi-user service. It has no user authentication, tenant isolation, rate limiting, malware scanning, or TLS termination. Do not expose it directly to the public internet or upload confidential documents. Before public deployment, add authentication, authorization, request limits, HTTPS/reverse proxy, secret management, backups, and abuse monitoring. A local Ollama service is not automatically reachable by a free cloud-hosted frontend.

## Next upgrades
- OCR for scanned PDFs
- Optional cross-encoder reranker
- User authentication and per-user document isolation
- Evaluation harness with labelled relevance judgments
- OpenTelemetry/Langfuse tracing
- Streaming responses and live-data tools
