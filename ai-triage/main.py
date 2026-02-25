from __future__ import annotations

import os
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

app = FastAPI(title="Local AI SOC Triage API", version="0.1.0")


class SecurityEvent(BaseModel):
    source: str = Field(..., description="Telemetry source (suricata, endpoint, cloudtrail, etc.)")
    title: str
    severity: str
    raw_log: str
    tags: list[str] = Field(default_factory=list)


class TriageResult(BaseModel):
    summary: str
    confidence: str
    mitre_techniques: list[str]
    next_actions: list[str]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/triage", response_model=TriageResult)
async def triage_event(event: SecurityEvent) -> TriageResult:
    prompt = f"""
You are a SOC L1/L2 analyst assistant.
Analyze the event below and respond in JSON with keys:
summary, confidence (low|medium|high), mitre_techniques (array), next_actions (array).

Event title: {event.title}
Source: {event.source}
Severity: {event.severity}
Tags: {', '.join(event.tags) if event.tags else 'none'}
Raw log:
{event.raw_log}
""".strip()

    payload: dict[str, Any] = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "format": "json",
        "stream": False,
    }

    async with httpx.AsyncClient(timeout=60) as client:
        try:
            response = await client.post(f"{OLLAMA_URL}/api/generate", json=payload)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise HTTPException(status_code=502, detail=f"Ollama request failed: {exc}") from exc

    model_output = response.json().get("response", "")
    if not model_output:
        raise HTTPException(status_code=502, detail="Ollama returned an empty response")

    try:
        result = TriageResult.model_validate_json(model_output)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Invalid model JSON response: {exc}") from exc

    return result
