# `docs/ARCHITECTURE.md`

## Stack
- FastAPI
- SQLAlchemy
- PostgreSQL
- Alembic
- Pydantic
- pwdlib / Argon2
- PyJWT

## File Responsibilities

```text
main.py
→ routes and request orchestration

models.py
→ SQLAlchemy ORM models

schemas.py
→ Pydantic API schemas

database.py
→ engine/session/get_db

security.py
→ password hashing, verification and JWT creation

config.py
→ environment configuration

alembic/
→ schema migrations
```

## Data Model

```text
User
├── id PK
├── username UNIQUE NOT NULL
└── password_hash NOT NULL

User 1 ─────< Prompt

Prompt
├── id PK
├── title
├── category
├── content
├── is_pinned
├── last_opened_at
├── user_id FK → User.id
└── embedding VECTOR(384)
```

Each Prompt belongs to one User.

The embedding stores the semantic representation of the prompt content, generated using `sentence-transformers/all-MiniLM-L6-v2`.

PostgreSQL uses the `pgvector` extension to store embeddings and perform cosine similarity searches.    

## Authentication

Registration:

```text
username/password
→ validate
→ hash password
→ store User
```

Login:

```text
username/password
→ verify password
→ JWT(sub=user.id, exp)
→ HttpOnly cookie
```

Current user:

```text
cookie
→ verify JWT
→ read sub
→ query User
→ return User ORM object
```

`GET /auth/me` returns safe current-user information.

Logout deletes the authentication cookie.

## Authorization

All prompt endpoints require authentication.

Lists:

```text
Prompt.user_id == current_user.id
```

Single-resource queries:

```text
Prompt.id == requested_id
AND
Prompt.user_id == current_user.id
```

New prompts receive:

```python
user_id=current_user.id
```

The frontend never chooses prompt ownership.

## Semantic Search

PromptVault uses vector embeddings to retrieve prompts based on semantic similarity.

Stored prompt embeddings:

```text
Prompt content
→ embedding model (all-MiniLM-L6-v2)
→ 384-dimensional embedding
→ PostgreSQL pgvector
```

Search workflow:

```text
User search query
→ Transformers.js in frontend
→ ONNX all-MiniLM-L6-v2
→ 384-dimensional query embedding
→ POST /api/prompts/semantic-search
→ validate embedding
→ filter prompts by current_user.id
→ pgvector cosine similarity
→ ranked prompt results
```

The frontend applies a minimum similarity threshold of 0.30 to filter returned results.

The backend remains responsible for authentication, embedding validation, ownership filtering, and similarity retrieval.

## Embedding Backfill

Existing prompts require embeddings before they can participate in semantic search.

The backfill process:

```text
Find prompts without embeddings
→ generate embeddings in batches
→ update PostgreSQL records
→ verify completion
```

The backfill script processes records in batches and skips prompts that already have embeddings.

## Database Changes

Schema changes use:

```text
change SQLAlchemy model
→ alembic revision --autogenerate
→ inspect migration
→ alembic upgrade head
→ verify PostgreSQL
```

Alembic, not `create_all()`, owns ongoing schema evolution.

## Configuration

Secrets such as JWT signing keys live in environment variables.

```text
.env
→ local real values, ignored

.env.example
→ required-variable template, committed
```