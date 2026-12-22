# SENTINAL AI
### Your Knowledge. Your Intelligence.

**A local-first AI knowledge assistant that helps you interact with your documents using natural language.**

SENTINAL AI is a personal knowledge assistant built around Retrieval-Augmented Generation (RAG). It allows you to upload PDF documents, ask questions about their contents, and receive AI-generated answers supported by relevant document excerpts and page references.

The goal behind this project is simple: make document-based knowledge easier to access while keeping the entire workflow local, without depending on paid AI APIs.

## What can SENTINAL AI do?

- **PDF Processing:** Extracts text from uploaded PDFs and divides it into manageable, page-aware chunks.
- **Semantic Search:** Uses sentence-transformer embeddings to find information based on meaning.
- **Hybrid Retrieval:** Combines semantic search with BM25 keyword search using Reciprocal Rank Fusion.
- **Local AI Responses:** Uses Ollama to generate answers based on retrieved document context.
- **Source References:** Displays relevant document excerpts, filenames, and page references.
- **Conversation History:** Stores chat history locally using SQLite.
- **Calculator Tool:** Supports basic arithmetic through a restricted calculator.
- **Performance Metrics:** Tracks request latency, p50/p95 latency, and success rate.

## How it works

SENTINAL AI follows a Retrieval-Augmented Generation workflow:

1. **Upload:** The user uploads a PDF document.
2. **Extract:** Text is extracted and divided into page-aware chunks.
3. **Index:** The chunks are converted into embeddings and stored in ChromaDB.
4. **Retrieve:** A question is processed using semantic and BM25 retrieval.
5. **Generate:** Relevant context is passed to a locally running language model through Ollama.
6. **Respond:** The answer is displayed with source excerpts and page references.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI |
| Language | Python |
| Local LLM | Ollama |
| Default model | Qwen 2.5 3B |
| Embeddings | Sentence Transformers |
| Vector Database | ChromaDB |
| Keyword Search | BM25 |
| Hybrid Ranking | Reciprocal Rank Fusion |
| Local Storage | SQLite |
| PDF Extraction | pypdf |
| Containerization | Docker Compose |
| Testing | Pytest, GitHub Actions |

## Getting Started

### Prerequisites

- Windows 10/11, macOS, or Linux
- Python 3.11 for local development
- Docker Desktop or Docker Engine with Compose (for Docker setup)
- Ollama
- Internet access for initial package, model, and embedding downloads
- Recommended: 16 GB RAM

The project does not require a paid API key. However, local model downloads and hardware usage still require storage, internet access, and electricity.

### Option 1: Run with Docker

1. Install Docker Desktop and make sure it is running.
2. Clone this repository:

   ```bash
   git clone https://github.com/Euniceblessy/sentinal-ai.git
   cd sentinal-ai
   ```

3. Create your environment file:

   ```bash
   cp .env.example .env
   ```

   On Windows, you can also copy `.env.example` to `.env` using File Explorer.

4. Build and start the services:

   ```bash
   docker compose up --build -d
   ```

5. Download the language model:

   ```bash
   docker compose exec ollama ollama pull qwen2.5:3b
   ```

6. Open the application:

   - **SENTINAL AI:** http://localhost:8501
   - **API Documentation:** http://localhost:8000/docs
   - **Health Check:** http://localhost:8000/health

The first startup may take some time because dependencies and models need to be downloaded.

### Option 2: Run Locally

1. Clone the repository:

   ```bash
   git clone https://github.com/Euniceblessy/sentinal-ai.git
   cd sentinal-ai
   ```

2. Create and activate a virtual environment:

   **Windows CMD:**

   ```cmd
   python -m venv .venv
   .venv\Scripts\activate.bat
   ```

   **macOS/Linux:**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Install Ollama and download the model:

   ```bash
   ollama pull qwen2.5:3b
   ```

5. Start the backend in the first terminal:

   ```bash
   uvicorn backend.main:app --reload
   ```

6. Start the frontend in a second terminal:

   ```bash
   streamlit run frontend/app.py
   ```

7. Open http://localhost:8501 in your browser.

## Using the Application

1. Upload a text-based PDF using the sidebar.
2. Index the document.
3. Ask questions in natural language.
4. Review the generated answer and expand the Sources section to inspect supporting excerpts and page references.
5. Try a calculation such as `calculate 18 * (4 + 2)`.
6. Start a new conversation whenever you want a separate session.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check API health |
| POST | `/documents/upload` | Upload a PDF |
| GET | `/documents` | List indexed documents |
| DELETE | `/documents/{document_id}` | Remove a document |
| POST | `/chat` | Ask a question |
| GET | `/history/{session_id}` | Retrieve conversation history |
| DELETE | `/history/{session_id}` | Clear conversation history |
| GET | `/search` | Search indexed content |
| GET | `/metrics` | View request metrics |

Interactive API documentation is available at `/docs` when the backend is running.

## Running Tests

Run the test suite from the project root:

```bash
pytest -q
```

The tests cover selected core functionality, including calculator restrictions and API health checks.

## Evaluation and Performance

I also included a benchmarking template to help evaluate retrieval quality.

A useful evaluation can compare:

- Semantic retrieval
- BM25 keyword retrieval
- Hybrid retrieval

Possible evaluation measures include Recall@5, citation correctness, and request latency.

The `/metrics` endpoint provides request-performance measurements. Answer faithfulness and retrieval quality require separate evaluation; they should not be assumed from latency metrics alone.

## Project Structure

```text
sentinal-ai/
│
├── backend/
│   ├── agent.py
│   ├── config.py
│   ├── db.py
│   ├── documents.py
│   ├── llm.py
│   ├── main.py
│   ├── retrieval.py
│   └── schemas.py
│
├── frontend/
│   └── app.py
│
├── tests/
├── docs/
├── assets/
├── .github/workflows/
│
├── Dockerfile.api
├── Dockerfile.frontend
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Current Limitations

SENTINAL AI is currently a local portfolio MVP. Some limitations are intentional and documented:

- OCR for scanned or image-only PDFs is not included.
- Answers may occasionally be inaccurate, so important information should be checked against the cited sources.
- The application does not currently include user authentication or multi-user access controls.
- Public production deployment requires additional security measures, including authentication, authorization, HTTPS, request limits, and secure secret management.
- Performance depends on the available hardware and local model.

Please do not expose the application directly to the public internet or upload confidential documents.

## Future Improvements

There are several areas I would like to explore as the project develops:

- OCR support for scanned PDFs
- Cross-encoder reranking for improved retrieval
- Improved retrieval and answer-quality evaluation
- Streaming AI responses
- User authentication and document-level access controls
- Observability and tracing with tools such as OpenTelemetry or Langfuse
- Additional agent tools and integrations

---

**Built as a hands-on exploration of local AI, Agentic RAG, hybrid search, and practical knowledge retrieval.**

*Your Knowledge. Your Intelligence.*