"""Offline CLI checks for the optional session evidence timeline."""
import html
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "fixtures" / "session_verify"


def cli(path, *args):
    return subprocess.run(
        [sys.executable, "-B", "-m", "verifaudit", "session-verify", str(path), *args],
        cwd=ROOT, capture_output=True, text=True, timeout=15,
    )


class SessionTimelineTests(unittest.TestCase):
    def test_stale_evidence_in_sequence_without_raw_command_or_output(self):
        path = FIXTURES / "codex-stale.jsonl"
        plain = cli(path, "--format", "md")
        report = cli(path, "--format", "md", "--timeline")
        self.assertEqual((plain.returncode, report.returncode), (1, 1))
        self.assertNotIn("## Timeline", plain.stdout)
        self.assertEqual(report.stdout, cli(path, "--format", "md", "--timeline").stdout)
        table = html.unescape(report.stdout.split("## Timeline\n\n")[1].split("\n\n")[0])
        self.assertEqual(table.splitlines()[2:], [
            "| codex-stale.jsonl | 2 | test run | pass | exit 0 |",
            "| codex-stale.jsonl | 3 | file | edit | src/app.py |",
            "| codex-stale.jsonl | 4 | claim | stale | — |",
        ])
        self.assertNotIn("pytest -q", report.stdout)
        self.assertNotIn("4 passed", report.stdout)

    def test_html_groups_sessions_before_sorting_by_sequence(self):
        report = cli(FIXTURES / "batch", "--format", "html", "--timeline")
        self.assertEqual(report.returncode, 1)
        table = report.stdout.split("<h2>Timeline</h2>")[1].split("</table>")[0]
        self.assertEqual(table.count("<tr><td>"), 3)
        self.assertLess(table.index("<td>a-verified.jsonl</td><td>3</td><td>claim</td><td>verified</td>"),
                        table.index("<td>nested/b-unbacked.jsonl</td><td>1</td><td>claim</td><td>unbacked</td>"))

    def test_logged_paths_are_plain_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "session.jsonl"
            source = (FIXTURES / "codex-stale.jsonl").read_text(encoding="utf-8")
            path.write_text(source.replace("src/app.py", "src/<b>x|y.py"), encoding="utf-8")
            for fmt, escaped in (("md", "src/&lt;b&gt;x&#124;y.py"), ("html", "src/&lt;b&gt;x|y.py")):
                report = cli(path, "--format", fmt, "--timeline")
                self.assertEqual(report.returncode, 1)
                self.assertIn(escaped, report.stdout)
                self.assertNotIn("<b>", report.stdout)

    def test_timeline_rejects_default_json_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "report.json"
            report = cli(FIXTURES / "unbacked.jsonl", "--timeline", "--out", str(target))
            self.assertEqual(report.returncode, 2)
            self.assertEqual(report.stdout, "")
            self.assertIn("--timeline", report.stderr)
            self.assertFalse(target.exists())
