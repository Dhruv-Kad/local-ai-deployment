"""Access-controlled gateway in front of a self-hosted Ollama instance.

All traffic flows: client -> gateway (auth + rate limit + audit) -> Ollama.
The gateway exposes an OpenAI-compatible surface by proxying Ollama's /v1 API.
"""
import json

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse

from . import audit, auth, config

app = FastAPI(title="Local AI Deployment Gateway")

# One shared async client for connection pooling. No total timeout: model
# generation can legitimately run for a while, especially the first token.
_client = httpx.AsyncClient(
    base_url=config.OLLAMA_URL,
    timeout=httpx.Timeout(connect=10.0, read=None, write=30.0, pool=None),
)


@app.get("/health")
async def health():
    """Liveness of the gateway and its connection to Ollama."""
    try:
        r = await _client.get("/api/tags")
        r.raise_for_status()
        models = [m["name"] for m in r.json().get("models", [])]
        return {"gateway": "ok", "ollama": "ok", "models": models}
    except httpx.HTTPError as exc:
        return JSONResponse(
            status_code=503, content={"gateway": "ok", "ollama": f"unreachable: {exc}"}
        )


@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    """OpenAI-compatible chat endpoint, proxied to Ollama's /v1 surface."""
    label = auth.authenticate(request)
    auth.enforce_rate_limit(label)

    try:
        body = await request.json()
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Body must be valid JSON.")

    body.setdefault("model", config.DEFAULT_MODEL)
    model = body.get("model", config.DEFAULT_MODEL)
    stream = bool(body.get("stream", False))
    path = "/v1/chat/completions"

    if stream:
        async def upstream():
            async with _client.stream("POST", path, json=body) as resp:
                audit.record(label, path, model, resp.status_code)
                async for chunk in resp.aiter_raw():
                    yield chunk

        return StreamingResponse(upstream(), media_type="text/event-stream")

    resp = await _client.post(path, json=body)
    audit.record(label, path, model, resp.status_code)
    return JSONResponse(status_code=resp.status_code, content=resp.json())


@app.on_event("shutdown")
async def _shutdown():
    await _client.aclose()
