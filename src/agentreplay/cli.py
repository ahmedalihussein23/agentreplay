import argparse
import json

from .core import read_events, replay_tool_results


def main():
    parser = argparse.ArgumentParser(
        prog="agentreplay",
        description="Inspect redacted JSONL traces; replay is deterministic and mock-only.",
    )
    parser.add_argument("trace")
    args = parser.parse_args()
    events = read_events(args.trace)
    print(json.dumps({
        "events": len(events),
        "tool_results": replay_tool_results(events),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
