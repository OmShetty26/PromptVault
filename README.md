# PromptVault

**A full-stack prompt management application with rich-text editing, dynamic variables, and semantic search.**

PromptVault helps users create, organize, edit, and retrieve reusable AI prompts. It combines a rich-text editing experience with reusable prompt variables and natural-language semantic search.

- **Live application:** https://promptvault-app-8w2n.onrender.com
- **Source code:** https://github.com/OmShetty26/PromptVault

## Features

### Prompt management
- Create, view, edit, and delete prompts.
- Organize prompts using categories.
- Pin frequently used prompts and access recently opened prompts.

### Rich-text editing
- Rich-text editing with Tiptap/ProseMirror.
- Dynamic variables using `{{variable_name}}` syntax.
- Synchronization of repeated variable occurrences.
- Compile and copy completed prompts.
- Undo/redo and keyboard shortcuts.

### Semantic search
- Natural-language prompt discovery.
- Browser-side query embedding generation using Transformers.js.
- 384-dimensional embeddings using `all-MiniLM-L6-v2`.
- PostgreSQL pgvector similarity search.
- Cosine-similarity ranking and frontend result filtering.

### Authentication
- User registration and authentication.
- Protected application functionality.
- User-specific prompt ownership and retrieval.

## Technology stack

| Area | Technologies |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Rich-text editor | Tiptap, ProseMirror |
| Backend | Python, FastAPI |
| ORM | SQLAlchemy |
| Database | PostgreSQL, Neon |
| Vector search | pgvector |
| Embeddings | all-MiniLM-L6-v2, Transformers.js |
| Migrations | Alembic |
| Testing | Pytest |
| Deployment | Docker, Render |
| Version control | Git, GitHub |

## Architecture

The React frontend communicates with the FastAPI backend for authentication and prompt-management operations. PostgreSQL stores application data. For semantic search, the browser generates an embedding for the user's query and sends that vector to the backend. The backend uses pgvector to compare it with stored prompt embeddings and returns ranked results belonging to the authenticated user.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Local development

### Prerequisites

- Git
- Python 3.12
- Node.js 24 and npm
- PostgreSQL with the pgvector extension available

### 1. Clone the repository

```bash
git clone https://github.com/OmShetty26/PromptVault.git
cd PromptVault
```

### 2. Configure the database and environment

Create a PostgreSQL database for local development and ensure the pgvector extension is available in it.

Create the backend environment file using the variables required by the backend configuration. If the repository contains an `.env.example`, copy it and fill in local values. Otherwise, inspect the backend settings/configuration and create a local `.env` containing the required variables. Do not commit `.env` files or use production credentials locally.

### 3. Install and run the backend

From the repository root:

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn main:app --reload
```

The API should be available at `http://localhost:8000`. Interactive API documentation is at `http://localhost:8000/docs`.

For PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`. Ensure the backend environment is configured to connect to your local PostgreSQL database before running migrations.

### 4. Install and run the frontend

Open a second terminal:

```bash
cd frontend
npm ci --include=optional
npm run dev
```

Open the local URL printed by Vite. Ensure the frontend API configuration points to the locally running backend.

### 5. Run checks

From the backend directory, with the test environment configured:

```bash
pytest
```

From the frontend directory:

```bash
npm run lint
npm run build
```

Use the actual script names in `frontend/package.json` if they differ.

## API documentation

When the backend is running:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Semantic-search evaluation

A small benchmark of ten natural-language queries was used to evaluate retrieval: nine queries had a designated expected prompt, and one query was unrelated. The expected prompt ranked first for all nine answerable queries. The unrelated query did not pass the configured `0.30` similarity threshold.

This is an encouraging functional check, not proof of general search quality. See [docs/SEMANTIC_SEARCH_EVALUATION.md](docs/SEMANTIC_SEARCH_EVALUATION.md).

## Deployment

The application uses a Docker-based build. The frontend is built into production assets and served by the FastAPI application. Render hosts the application, Neon provides managed PostgreSQL, and pgvector supports vector similarity search.

Live application: https://promptvault-app-8w2n.onrender.com

Production credentials and database connection strings must be configured in the hosting environment, never committed to the repository.

## Scope and limitations

- Semantic search uses embedding similarity; it does not use an LLM to generate answers.
- Search quality depends on the embedding model, query wording, prompt collection, and similarity threshold.
- The benchmark is small and uses one designated expected result per answerable query.
- The frontend currently applies a `0.30` minimum similarity threshold. This is an empirical project setting, not a universal relevance boundary.

## Documentation

- [Architecture and technical decisions](docs/ARCHITECTURE.md)
- [Semantic-search evaluation](docs/SEMANTIC_SEARCH_EVALUATION.md)

## Component Documentation

For more detailed setup and implementation information:

- [Frontend Documentation](frontend/README.md)
- [Backend Documentation](backend/README.md)
- [Overall Architecture](docs/ARCHITECTURE.md)
- [Semantic Search Evaluation](docs/SEMANTIC_SEARCH_EVALUATION.md)
