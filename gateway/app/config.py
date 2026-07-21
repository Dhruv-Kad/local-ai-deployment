"""Configuration loaded from environment variables (see .env.example)."""
import os


def _parse_api_keys(raw: str) -> dict[str, str]:
    """Parse "key:label,key2:label2" into {key: label}."""
    keys: dict[str, str] = {}
    for entry in raw.split(","):
        entry = entry.strip()
        if not entry:
            continue
        key, _, label = entry.partition(":")
        key = key.strip()
        if key:
            keys[key] = label.strip() or "unlabeled"
    return keys


OLLAMA_URL: str = os.environ.get("OLLAMA_URL", "http://ollama:11434").rstrip("/")
API_KEYS: dict[str, str] = _parse_api_keys(os.environ.get("API_KEYS", ""))
RATE_LIMIT_PER_MIN: int = int(os.environ.get("RATE_LIMIT_PER_MIN", "60"))
DEFAULT_MODEL: str = os.environ.get("DEFAULT_MODEL", "llama3.2:3b")
AUDIT_LOG_PATH: str = os.environ.get("AUDIT_LOG_PATH", "/app/logs/audit.log")
