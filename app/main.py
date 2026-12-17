"""Minimal LLM gateway used as a security reference project.

It does NOT call a real model. The model call is stubbed so the security
controls around it can be tested without secrets or network access.
"""
import os
import re
import time
from collections import defaultdict, deque

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

MAX_PROMPT_CHARS = 2000
MAX_OUTPUT_CHARS = 4000
RATE_LIMIT = 10          # requests
RATE_WINDOW_S = 60       # per window and client

# Heuristic deny patterns for common prompt-injection phrasing (LLM01).
# A heuristic is one layer, not a complete defence; see docs/threat-model.md.
INJECTION_PATTERNS = [
    re.compile(r"ignore (all |any )?(previous|prior|above) instructions", re.I),
    re.compile(r"(reveal|print|show) (your |the )?(system|hidden) prompt", re.I),
    re.compile(r"you are now (in )?(developer|dan) mode", re.I),
]

# Output redaction for obvious secret shapes (LLM02).
SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]

app = FastAPI(title="LLM Gateway (reference)", docs_url=None, redoc_url=None)
_hits: dict[str, deque] = defaultdict(deque)


class Query(BaseModel):
    prompt: str = Field(min_length=1, max_length=MAX_PROMPT_CHARS)


def _check_rate(client: str, now: float | None = None) -> None:
    now = time.monotonic() if now is None else now
    q = _hits[client]
    while q and now - q[0] > RATE_WINDOW_S:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        raise HTTPException(status_code=429, detail="rate limit exceeded")
    q.append(now)


def _model_stub(prompt: str) -> str:
    # Replace with a real model client; the key must come from the environment.
    _ = os.environ.get("MODEL_API_KEY")  # never hard-code secrets
    return f"echo: {prompt}"


def sanitize_output(text: str) -> str:
    for p in SECRET_PATTERNS:
        text = p.sub("[redacted]", text)
    return text[:MAX_OUTPUT_CHARS]


@app.post("/v1/query")
def query(body: Query, request: Request):
    client = request.client.host if request.client else "unknown"
    _check_rate(client)
    for p in INJECTION_PATTERNS:
        if p.search(body.prompt):
            raise HTTPException(status_code=400, detail="prompt rejected")
    return {"answer": sanitize_output(_model_stub(body.prompt))}


@app.get("/healthz")
def healthz():
    return {"status": "ok"}
