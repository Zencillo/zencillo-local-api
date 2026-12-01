"""Sanitized live feed plus three-hour station history files."""
from __future__ import annotations

from collections import deque
from datetime import datetime
import json
from pathlib import Path
from threading import Lock
from typing import Any


_PRIVATE_PARTS = (
    "password", "contrasena", "clave", "secret", "token", "authorization",
    "usuario", "user", "identificacion", "nombre", "correo", "email",
    "telefono", "placa", "tarjeta", "card", "voucher", "peticion", "xml",
)


def _safe(value: Any, key: str = "") -> Any:
    normalized = key.casefold().replace("_", "")
    if key and any(part in normalized for part in _PRIVATE_PARTS):
        return "***"
    if isinstance(value, dict):
        return {str(item_key): _safe(item, str(item_key)) for item_key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_safe(item) for item in value[:100]]
    if isinstance(value, str):
        return value if len(value) <= 2000 else value[:2000] + "…"
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return str(value)[:2000]


class LiveLogs:
    def __init__(self, limit: int = 300, history_dir: Path | None = None) -> None:
        self._items: deque[dict[str, object]] = deque(maxlen=limit)
        self._lock = Lock()
        self._history_dir = history_dir

    def add(self, operation: str, status: int, elapsed_ms: int, code: str = "",
            *, request: Any = None, response: Any = None, error: Any = "") -> None:
        now = datetime.now().astimezone()
        item = {
            "time": now.isoformat(timespec="milliseconds"),
            "operation": operation,
            "status": status,
            "elapsedMs": elapsed_ms,
            "code": code,
        }
        history = {
            **item,
            "request": _safe(request),
            "response": _safe(response),
            "error": _safe(error),
        }
        with self._lock:
            self._items.append(item)
            self._write(now, history)

    def _write(self, now: datetime, item: dict[str, Any]) -> None:
        if self._history_dir is None:
            return
        self._history_dir.mkdir(parents=True, exist_ok=True)
        block = (now.hour // 3) * 3
        target = self._history_dir / f"local_api_{now:%Y-%m-%d}_{block:02d}00.txt"
        with target.open("a", encoding="utf-8") as output:
            output.write(json.dumps(item, ensure_ascii=False, separators=(",", ":")))
            output.write("\n")

    def items(self) -> list[dict[str, object]]:
        with self._lock:
            return list(reversed(self._items))
