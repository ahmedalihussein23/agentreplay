# AgentReplay

AgentReplay is a local-first JSONL utility for inspecting recorded AI-agent tool results. It applies heuristic credential redaction when writing traces and groups saved tool results for deterministic, mock-only replay. It never calls a model or re-executes a recorded tool.

## Problem

Agent traces are useful for debugging, but replaying a trace can accidentally repeat side effects, while sharing raw logs can expose credentials. AgentReplay provides a small, inspectable format and a deliberately data-only replay boundary.

## Features

- Append structured JSON events to JSONL.
- Redact common credential field names and common token-shaped strings on write.
- Validate event structure and identify malformed JSONL line numbers.
- Group recorded `tool_result` values by tool without executing them.
- Run locally with no runtime dependencies or network calls.

## Install

Requires Python 3.11 or later.

```bash
git clone https://github.com/ahmedalihussein23/agentreplay.git
cd agentreplay
python -m pip install .
```

## Quick start

```python
from agentreplay.core import append_event

append_event("trace.jsonl", {
    "type": "tool_result",
    "tool": "search",
    "result": {"matches": 2},
    "api_key": "example-value",
})
```

Inspect and group recorded results:

```bash
agentreplay trace.jsonl
```

The `api_key` value is replaced before the record is written. Review traces before sharing: heuristic redaction cannot guarantee removal of every secret or personal detail.

## Compatibility

| Environment | Status |
|---|---|
| Python CLI / library | Tested locally on Python 3.12 |
| Agent Skills compatible hosts | Not applicable; this is a Python package, not an Agent Skill |
| Agent SDK integrations | No SDK adapter currently included |

## Scope compared with related tools

Projects such as [AgentTraceDown](https://github.com/nbn07/agent-tracedown), [Langfuse](https://github.com/langfuse/langfuse), and [AgentOps](https://github.com/AgentOps-AI/agentops) address broader tracing or observability workflows. AgentReplay is intentionally narrower: a dependency-free local JSONL writer and read-only mock grouping helper. No comparative performance or feature-superiority benchmark has been run.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests cover nested credential-field redaction, common credential patterns, malformed input, invalid event validation, grouping behavior, and the data-only replay boundary. They do not prove comprehensive secret or PII removal.

## Security and limitations

- The trace file is written where the caller directs it; protect the filesystem and inspect output before sharing.
- Redaction is heuristic and is not a substitute for secret scanning or privacy review.
- Replay returns saved values only. It does not recreate model sampling, network state, or tool side effects.
- No live model or agent-provider integration is included.

See [SECURITY.md](SECURITY.md) for reporting guidance.

## License

MIT. See [LICENSE](LICENSE).
