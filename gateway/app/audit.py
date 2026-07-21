"""Append-only audit logging of every proxied request."""
import json
import os
import sys
from datetime import datetime, timezone

from . import config

_log_file = None


def _open_log():
    global _log_file
    if _log_file is None:
        try:
            os.makedirs(os.path.dirname(config.AUDIT_LOG_PATH), exist_ok=True)
            _log_file = open(config.AUDIT_LOG_PATH, "a", encoding="utf-8")
        except OSError as exc:  # fall back to stdout if the path isn't writable
            print(f"audit: cannot open {config.AUDIT_LOG_PATH}: {exc}", file=sys.stderr)
            _log_file = sys.stdout
    return _log_file


def record(label: str, path: str, model: str, status: int) -> None:
    """Write one JSON line describing a completed request."""
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "caller": label,
        "path": path,
        "model": model,
        "status": status,
    }
    log = _open_log()
    log.write(json.dumps(entry) + "\n")
    log.flush()
