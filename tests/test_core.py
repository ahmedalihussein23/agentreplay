import tempfile
import unittest
from pathlib import Path

from agentreplay.core import append_event, read_events, redact, replay_tool_results


class TestAgentReplay(unittest.TestCase):
    def test_nested_field_and_bearer_secret_redaction(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            append_event(path, {
                "type": "tool_result",
                "tool": "lookup",
                "result": {"ok": 1, "headers": {"Authorization": "Bearer abcdefghijklmnop"}},
                "message": "Authorization: Bearer abcdefghijklmnop",
            })
            row = read_events(path)[0]
            self.assertEqual(row["result"]["headers"]["Authorization"], "[REDACTED]")
            self.assertIn("Bearer [REDACTED]", row["message"])
            self.assertEqual(replay_tool_results([row]), {"lookup": [{"ok": 1, "headers": {"Authorization": "[REDACTED]"}}]})

    def test_common_provider_and_github_token_patterns(self):
        sample = "key=sk-1234567890123456 and " + "ghp_" + ("1" * 36)
        cleaned = redact(sample)
        self.assertNotIn("sk-1234567890123456", cleaned)
        self.assertNotIn("ghp_" + ("1" * 36), cleaned)

    def test_invalid_jsonl_reports_line(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.jsonl"
            path.write_text('{"type":"ok"}\\n{bad\\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "line 2"):
                read_events(path)

    def test_rejects_invalid_events(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            with self.assertRaises(ValueError):
                append_event(path, {"type": " "})
            path.write_text('[1,2]\\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                read_events(path)

    def test_replay_is_data_only_and_groups_multiple_results(self):
        events = [
            {"type": "tool_result", "tool": "search", "result": {"n": 1}},
            {"type": "tool_call", "tool": "delete", "arguments": {"id": 7}},
            {"type": "tool_result", "tool": "search", "result": {"n": 2}},
        ]
        self.assertEqual(replay_tool_results(events), {"search": [{"n": 1}, {"n": 2}]})

    if __name__ == "__main__":
        unittest.main()
