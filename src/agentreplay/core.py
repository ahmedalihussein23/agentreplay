from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterable, Any


_KEY_SECRET = re.compile(r"(?i)(api[_-]?key|access[_-]?token|refresh[_-]?token|token|password|passwd|secret|authorization|cookie)")
_TEXT_SECRETS = (
    re.compile(r"(?i)(\\bBearer\\s+)[A-Za-z0-9._~+/=-]{8,}"),
    re.compile(r"\\b(?:sk|rk|pk)-[A-Za-z0-9_-]{12,}\\b"),
    re.compile(r"\\bgh[pousr]_[A-Za-z0-9]{20,}\\b"),
    re.compile(r"\\bAKIA[0-9A-Z]{16}\\b"),
)


def redact(value: Any) -> Any:
    """Heuristically redact common credential fields and token-shaped strings.

    This is a safety aid, not a complete secret or personal-data detector.
    """
    if isinstance(value, dict):
        return {
            str(key): "[REDACTED]" if _KEY_SECRET.search(str(key)) else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, str):
        cleaned = value
        for pattern in _TEXT_SECRETS:
            cleaned = pattern.sub(lambda match: (match.group(1) if match.lastindex else "") + "[REDACTED]", cleaned)
        cleaned = re.sub(
            r"(?i)(api[_-]?key|access[_-]?token|refresh[_-]?token|token|password|passwd|secret)\\s*[:=]\\s*([^\\s,;]+)",
            r"\\1=[REDACTED]",
            cleaned,
        )
        return cleaned
    return value


def append_event(path: str | Path, event: dict) -> None:
    if not isinstance(event, dict) or not isinstance(event.get("type"), str) or not event["type"].strip():
        raise ValueError("event must be an object with a non-empty string type")
    with Path(path).open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(redact(event), ensure_ascii=False, separators=(",", ":")) + "\\n")


def read_events(path: str | Path) -> list[dict]:
    out = []
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSONL at line {number}") from exc
        if not isinstance(item, dict):
            raise ValueError(f"event at line {number} is not an object")
        if not isinstance(item.get("type"), str) or not item["type"].strip():
            raise ValueError(f"event at line {number} has no non-empty string type")
        out.append(item)
    return out


def replay_tool_results(events: Iterable[dict]) -> dict[str, list[Any]]:
    """Group recorded results by tool. Never invokes a tool or external service."""
    results: dict[str, list[Any]] = {}
    for event in events:
        if event.get("type") == "tool_result" and isinstance(event.get("tool"), str):
            results.setdefault(event["tool"], []).append(event.get("result"))
    return results
