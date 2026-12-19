# SmartQuery Frontend

React + Vite + Tailwind CSS frontend for the SmartQuery project.

## 1. Install dependencies

From the `frontend` directory:

```bash
npm install
```

Tailwind CSS v4 dependencies (if not already installed):

```bash
npm install tailwindcss @tailwindcss/vite
```

The existing `vite.config.js` should keep the Vite DevTools setting and include the Tailwind plugin:

```js
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  devtools: { apply: 'serve' },
  plugins: [react(), tailwindcss()],
})
```

## 2. Start the frontend

```bash
npm run dev
```

## 3. Start the backend

From the project root, activate the project virtual environment and install the backend dependencies:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1
pip install -r backend/requirements-api.txt
uvicorn backend.api:app --reload
```

Set these values in the root `.env` file before using chat:

```dotenv
QDRANT_URL=...
QDRANT_API_KEY=...
GROQ_API_KEY=...
```

The API creates the `smartquery_qa_cache` Qdrant collection automatically. It stores cached question and answer pairs separately from the document collection. Optional settings are `QA_CACHE_COLLECTION_NAME`, `QA_CACHE_MATCH_THRESHOLD` (default `0.92`), `COLLECTION_NAME` (default `documents`), and `FRONTEND_ORIGINS` (comma-separated; defaults to localhost ports 5173).

The chat API uses the Q&A cache as its retrieval corpus; it does not require raw source documents or a document indexing step.

### Backend tests

```bash
python -m pytest backend/tests -q
```

These tests mock Qdrant and Groq interactions, so they do not require live credentials.

## 4. Backend API contract

The frontend currently sends:

`POST http://localhost:8000/api/chat`

Request JSON:

```json
{ "query": "What is AI?" }
```

Expected response JSON:

```json
{
  "answer": "Artificial intelligence ...",
  "cache_hit": true,
  "tokens_saved": 120
}
```

You can change the backend URL by creating `frontend/.env`:

```dotenv
VITE_API_BASE_URL=http://localhost:8000
```

On a cache hit, the backend retrieves the closest saved Q&A record from Qdrant and returns its answer without calling Groq. On a cache miss, Groq generates an answer and the backend saves the query and answer in Qdrant for future retrieval. `tokens_saved` is an estimate based on the cached answer's word count.

## 5. Files

- `src/App.jsx` — app state and chat flow
- `src/components/Sidebar.jsx` — navigation and chat history
- `src/components/ChatHeader.jsx` — top header and cache status
- `src/components/WelcomeScreen.jsx` — welcome state and prompt suggestions
- `src/components/ChatMessage.jsx` — user/assistant message rendering
- `src/components/ChatInput.jsx` — message composer
- `src/services/chatApi.js` — backend API request
- `src/index.css` — Tailwind import and responsive UI styles

Chat history is currently held in React state and resets on page refresh. Persistent conversation history can be added later through the backend.
