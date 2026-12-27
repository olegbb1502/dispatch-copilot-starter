import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Settings:
    database_url: str = os.getenv("DATABASE_URL", "postgresql://copilot:copilot@localhost:5432/copilot")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    mcp_url: str = os.getenv("MCP_URL", "http://localhost:8001/mcp")
    mcp_secret: str = os.getenv("MCP_SECRET", "local-demo-only")
    ollama_url: str = os.getenv("OLLAMA_URL", "http://localhost:11434")
    chat_model: str = os.getenv("CHAT_MODEL", "qwen3.5:4b")
    embed_model: str = os.getenv("EMBED_MODEL", "qwen3-embedding:0.6b")
    think: bool = os.getenv("THINK", "false").lower() == "true"
    num_ctx: int = int(os.getenv("NUM_CTX", "4096"))
    model_timeout: float = float(os.getenv("MODEL_TIMEOUT", "90"))
    model_slots: int = int(os.getenv("MODEL_SLOTS", "2"))


settings = Settings()
