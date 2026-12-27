# `docs/ARCHITECTURE.md`

## Stack
- React + Vite
- React Router
- Tailwind CSS
- Tiptap / ProseMirror
- Lucide React
- Transformers.js
- ONNX Runtime (through the Transformers.js inference pipeline)

## Application Layout

Public auth pages:

```text
/login
/register
```

Authenticated application:

```text
AppLayout
├── Sidebar
└── Main routed content
    ├── /
    ├── /create
    └── /prompt/:id
```

Login/Register should use the full viewport without the sidebar.

## Prompt State

Keep one source of truth:

```js
prompts
```

Derive:

```js
pinnedPrompts
recentPrompts
```

UI-only state includes:

```text
openMenuId
editingPromptId
renameValue
```

## Editor

Backend stores plain templates:

```text
Write to {{company}} about {{topic}}.
```

Frontend converts them into structured Tiptap nodes.

```text
template text
→ Tiptap JSON
→ Variable nodes
→ React VariableChip NodeViews
```

Variable attributes:

```text
name  = persistent
value = temporary
```

Normal serialization preserves `{{variable}}`.

Compile serialization replaces variables with temporary values.

## Semantic Search

Semantic search allows users to find prompts using natural-language queries rather than exact keyword matches.

Workflow:

```text
Search query
→ Transformers.js
→ ONNX all-MiniLM-L6-v2
→ 384-dimensional embedding
→ backend semantic-search API
→ ranked results
→ similarity threshold filtering
```

The frontend is responsible for query embedding generation and displaying ranked results.

The backend handles embedding validation, user-specific filtering, and vector similarity retrieval.

The current minimum similarity threshold is 0.30, based on the project's initial evaluation benchmark.

## Authentication

Global state:

```text
authStatus:
- checking
- authenticated
- unauthenticated

currentUser:
- null
- { id, username }
```

On application startup:

```text
GET /auth/me
→ 200: restore user
→ 401: unauthenticated
```

Authenticated requests use:

```js
credentials: "include"
```

Public login and registration routes are separated from the protected application layout.

The backend manages JWT authentication through an HttpOnly cookie. The frontend tracks authentication status and current-user information.

## Styling

PromptVault uses:
- dark neutral productivity UI
- restrained colors
- consistent spacing/radii
- workspace layout rather than excessive cards
- explicit hover/focus/loading/error states
- restrained motion

Frontend styling should follow `docs/UI_STYLE_GUIDE.md`.