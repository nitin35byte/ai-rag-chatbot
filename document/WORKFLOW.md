# RAG Chatbot Workflow

This document outlines the major components and flow for the `rag-chatbot` project. The directory structure is shown below, followed by a step-by-step description of how uploads, processing, storage and queries work in the system.

```
rag-chatbot/
│
├── app/
│   │
│   ├── main.py                # FastAPI entry point
│   ├── config.py              # Environment & settings
│   │
│   ├── api/                   # API Layer (Controllers)
│   │   ├── upload.py
│   │   └── query.py
│   │
│   ├── schemas/               # Pydantic models (DTOs)
│   │   ├── document.py
│   │   ├── query.py
│   │   └── response.py
│   │
│   ├── services/              # Business Logic Layer
│   │   ├── extraction_service.py
│   │   ├── validation_service.py
│   │   ├── chunking_service.py
│   │   ├── embedding_service.py
│   │   ├── vector_store_service.py
│   │   ├── retriever_service.py
│   │   └── llm_service.py
│   │
│   ├── core/                  # Core utilities
│   │   ├── logger.py
│   │   ├── exceptions.py
│   │   └── security.py
│   │
│   ├── db/                    # Database Layer
│   │   ├── connection.py
│   │   └── pgvector_setup.py
│   │
│   └── utils/
│       ├── encoding.py
│       └── file_helpers.py
│
├── tests/
│   ├── test_extraction.py
│   ├── test_chunking.py
│   └── test_retrieval.py
│
├── .env
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── README.md
└── pyproject.toml
```

---

## High-level Workflow

### 1. Application Startup

- `app/main.py` boots the FastAPI server, loading configurations from `app/config.py` and initializing database connections.
- API routes under `app/api` are mounted, including endpoints for document upload and querying.

### 2. Document Upload Flow

1. **API Endpoint**: `app/api/upload.py` exposes POST `/upload` that accepts files.
2. **Validation**: `validation_service.py` validates file types and size.
3. **Extraction**: `extraction_service.py` reads text from the document (PDF, DOCX, etc.) using helpers in `utils/file_helpers.py` and `utils/encoding.py`.
4. **Chunking**: Text is divided into smaller passages by `chunking_service.py` (e.g., using LangChain text splitters).
5. **Embedding**: Each chunk is converted to vector embeddings by `embedding_service.py` (OpenAI or local model).
6. **Storage**: `vector_store_service.py` upserts embeddings (with metadata) into the vector store (Postgres+pgvector via `db/connection.py`).

### 3. Query Flow

1. **API Endpoint**: `app/api/query.py` handles POST `/query` with user prompt.
2. **Retrieval**: `retriever_service.py` uses the vector store to perform similarity search on the stored embeddings, returning top-k chunks.
3. **LLM Completion**: `llm_service.py` combines the retrieved context with the user query, formats a prompt, and calls an LLM to generate the final answer.
4. **Response**: Result is packaged into a `schemas/response.py` model and returned to the client.

### 4. Supporting Components

- **Schemas** under `app/schemas` define request and response payloads ensuring data consistency.
- **Core utilities** provide common functions (logging, custom exceptions, security helpers).
- **Database Layer** encapsulates connection logic and initial setup for pgvector.
- **Tests** exercise critical flows such as extraction, chunking, and retrieval to ensure components behave as expected.

### 5. Deployment & Environment

- `.env` stores configuration values (API keys, database URL).
- `Dockerfile` and `docker-compose.yml` orchestrate containerized deployment with a Postgres instance preconfigured for pgvector.
- `requirements.txt` / `pyproject.toml` list Python dependencies.

---

## Sequence Diagram

```mermaid
sequenceDiagram
    participant Client
    participant API as FastAPI
    participant Validation
    participant Extraction
    participant Chunking
    participant Embedding
    participant VectorStore
    participant Retriever
    participant LLM

    Client->>API: POST /upload file
    API->>Validation: validate file
    Validation-->>API: valid
    API->>Extraction: extract text
    Extraction->>Chunking: split text
    Chunking->>Embedding: create vectors
    Embedding->>VectorStore: upsert embeddings
    VectorStore-->>API: success
    API-->>Client: 200 OK

    Client->>API: POST /query {prompt}
    API->>Retriever: search vectors
    Retriever->>VectorStore: similarity query
    VectorStore-->>Retriever: top documents
    Retriever->>LLM: generate answer
    LLM-->>API: response text
    API-->>Client: answer
```

## Notes & Tips

- Keep each service focused; business logic should not bleed into API controllers.
- Use `core/logger` for consistent logging across modules.
- Write unit tests for services; API tests can be added later.
- Consider adding caching or rate-limiting in `core/security` for production.

---

This workflow document should help new contributors understand how the pieces interconnect and where to make changes for new features.