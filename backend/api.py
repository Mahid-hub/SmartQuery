"""FastAPI endpoints used by the SmartQuery frontend."""

import os
from pathlib import Path
import sys

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
load_dotenv(BACKEND_DIR.parent / ".env")

from src.generator import generate_model_answer  # noqa: E402
from src.qa_cache import find_cached_answer, save_answer  # noqa: E402

app = FastAPI(title="SmartQuery API")
allowed_origins = os.getenv(
    "FRONTEND_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,https://smartquiery.netlify.app",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in allowed_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    query: str = Field(min_length=1, max_length=4000)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/chat")
def chat(request: ChatRequest):
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=422, detail="Query cannot be empty.")

    try:
        # The Q&A cache is the RAG knowledge base: retrieve a prior answer
        # semantically and return it without spending tokens on another model call.
        cached = find_cached_answer(query)
        if cached:
            # This estimate reflects the answer tokens returned without a model call.
            tokens_saved = max(1, len(cached["answer"].split()))
            return {
                "answer": cached["answer"],
                "cache_hit": True,
                "tokens_saved": tokens_saved,
            }

        # No cached record matched, so generate a fresh answer and add it to the
        # Q&A retrieval corpus for future requests.
        answer = generate_model_answer(query).strip()
        if not answer:
            raise RuntimeError("The language model returned an empty answer.")
        save_answer(query, answer)
        return {"answer": answer, "cache_hit": False, "tokens_saved": 0}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Unable to answer query: {exc}") from exc
