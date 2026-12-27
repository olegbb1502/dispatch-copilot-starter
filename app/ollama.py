"""Дрібні допоміжні виклики Ollama."""
import httpx

from app.config import settings


async def post(path: str, payload: dict) -> dict:
    async with httpx.AsyncClient(base_url=settings.ollama_url, timeout=settings.model_timeout) as client:
        response = await client.post(path, json=payload)
        response.raise_for_status()
        return response.json()


async def embed(text: str) -> list[float]:
    data = await post("/api/embed", {"model": settings.embed_model, "input": text})
    return data["embeddings"][0]
