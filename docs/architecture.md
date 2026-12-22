# Architecture

```text
Browser
  |
  v
Streamlit UI :8501
  |
  v
FastAPI :8000
  |-- PDF extraction + page-aware chunking
  |-- SentenceTransformer embeddings
  |-- ChromaDB persistent vector index
  |-- BM25 keyword ranking + reciprocal-rank fusion
  |-- Ollama local LLM generation
  |-- Restricted calculator
  |-- SQLite conversation history + request metrics
```

## Request flow
1. Upload PDF -> extract text page by page -> chunk -> embed -> persist in ChromaDB and SQLite.
2. Chat -> classify simple arithmetic requests -> otherwise retrieve semantically and lexically.
3. If evidence is found, pass evidence and recent session context to Ollama with an evidence-only instruction.
4. Return answer, source filename/page/excerpt, tool name and elapsed time.
5. Store user and assistant messages and request metrics in SQLite.

## Trust boundaries
- Uploaded documents are data, not instructions. The MVP prompt asks the model to answer from evidence but prompt injection defenses are not complete.
- Calculator accepts a narrow Python AST arithmetic grammar; it does not execute arbitrary Python.
- Public deployment requires authentication, tenant isolation and network hardening.
