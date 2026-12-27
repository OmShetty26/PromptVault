# PromptVault Architecture

## 1. High-level architecture

PromptVault is a full-stack application composed of:

- **React frontend:** user interface, prompt editing, authentication flows, and semantic-search interaction.
- **FastAPI backend:** API endpoints, request validation, authentication, business logic, and database access.
- **PostgreSQL:** persistent storage for users, prompts, and related application data.
- **pgvector:** vector storage and similarity comparison for prompt embeddings.
- **Transformers.js:** browser-side generation of semantic-search query embeddings.

The frontend communicates with the backend through HTTP API requests. The backend accesses PostgreSQL through SQLAlchemy.

## 2. Frontend

The frontend uses React, Vite, and Tailwind CSS. It renders the prompt-management interface, communicates with the API, and provides the rich-text editor through Tiptap/ProseMirror.

Prompt variables use a `{{variable_name}}` representation. The editor supports variable nodes/chips and synchronizes repeated occurrences. Users can fill variables, compile a prompt, and copy the completed text.

The frontend also generates semantic-search query embeddings in the browser and displays the ranked results returned by the backend.

## 3. Backend

The backend uses Python and FastAPI. Its responsibilities include:

- Authentication and protected routes.
- Request validation and application logic.
- User-specific access to prompt records.
- Prompt and category operations.
- Accepting query embeddings for semantic search.
- Querying PostgreSQL/pgvector and returning ranked results.

SQLAlchemy handles database interaction, while Alembic manages schema migrations. FastAPI provides interactive API documentation at `/docs`.

## 4. Database

PostgreSQL stores the application's relational data. SQLAlchemy models define application entities and relationships; Alembic migrations track schema changes.

The pgvector extension enables vector storage and similarity operations inside PostgreSQL. Prompt embeddings are 384-dimensional vectors generated using `all-MiniLM-L6-v2`.

Prompt records belong to their owning users. Semantic-search queries are restricted to the authenticated user's prompts.

## 5. Semantic-search pipeline

### Prompt embedding preparation

1. Prompt text is converted into an embedding using `all-MiniLM-L6-v2`.
2. The resulting 384-dimensional vector is stored with the prompt.
3. Existing prompts without embeddings can be processed by the project's backfill script.

### Query-time search

1. The user enters a natural-language query.
2. Transformers.js generates a query embedding in the browser.
3. The frontend sends the embedding to the semantic-search API.
4. The backend validates the vector and queries pgvector.
5. PostgreSQL compares the query vector with stored prompt vectors using cosine distance.
6. Results are ranked by cosine similarity and restricted to the authenticated user's prompts.
7. The frontend applies its minimum similarity threshold and displays the remaining results.

The frontend currently uses a minimum similarity threshold of `0.30`. Similarity is a ranking signal, not a probability.

### Why inference runs in the browser

A server-side embedding approach introduced substantial memory overhead for the production service. Browser-side inference avoids loading the heavier Python embedding stack into the constrained backend runtime. The backend remains responsible for vector validation and database retrieval.

## 6. Deployment

The application is deployed using Docker and Render:

- The Docker build creates the frontend production assets.
- The backend image contains the FastAPI application and built frontend assets.
- Render runs the web service.
- Neon provides the managed PostgreSQL database.
- pgvector supports semantic similarity queries.

Production credentials and database connection strings are configured in the hosting environment and must not be committed to the repository.

## 7. Key technical decisions

| Decision | Rationale |
|---|---|
| FastAPI | Python API framework with request validation and interactive API documentation. |
| PostgreSQL | Persistent relational storage. |
| pgvector | Vector storage and similarity search inside PostgreSQL. |
| all-MiniLM-L6-v2 | Compact sentence-embedding model for semantic retrieval. |
| Browser-side inference | Avoids loading the Python embedding model in the constrained production backend. |
| SQLAlchemy and Alembic | Structured database access and versioned schema migrations. |
| Docker | Repeatable application packaging and deployment. |

## 8. Scope

PromptVault is a prompt-management application with semantic retrieval. It does not generate AI responses, call an LLM to answer queries, or implement a retrieval-augmented generation (RAG) pipeline. Those capabilities are outside the project's intended scope.
