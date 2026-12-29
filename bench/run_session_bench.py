"""Exercise the existing VerifAudit CLI on six synthetic session fixtures."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures" / "session_verify"
FIELDS = ("contradicted", "stale", "tamper_findings", "total_claims", "unbacked", "verified")
# Counts match the original fixture contracts on the pinned core; four expected
# failures are positive evidence of detection, not four runner failures.
EXPECTED = {
    "claude-code-verified.jsonl": (0, (0, 0, 0, 1, 0, 1)),
    "codex-stale.jsonl": (1, (0, 1, 0, 1, 0, 0)),
    "contradicted.jsonl": (1, (1, 0, 0, 1, 0, 0)),
    "tamper.jsonl": (1, (0, 0, 6, 1, 0, 1)),
    "unbacked.jsonl": (1, (0, 0, 0, 1, 1, 0)),
    "xss-claim.jsonl": (0, (0, 0, 0, 1, 0, 1)),
}


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def run():
    env = {"PATH": os.defpath, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1"}
    results = []
    for name, (rc, counts) in EXPECTED.items():
        path = FIX / name
        require(path.is_file() and path.resolve() == path, "invalid fixture")
        cmd = [sys.executable, "-B", "-m", "verifaudit", "session-verify",
               str(path.relative_to(ROOT)), "--format", "json"]
        a = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, timeout=30, check=False)
        b = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, timeout=30, check=False)
        require(a.returncode == b.returncode == rc and a.stdout == b.stdout,
                f"unexpected result or nondeterminism: {name}")
        require(not a.stderr and not b.stderr, f"unexpected CLI diagnostic: {name}")
        report = json.loads(a.stdout)
        require(report.get("schema") == "verifaudit-session-verify/v1"
                and report.get("ok") is (rc == 0), f"schema/verdict mismatch: {name}")
        expected = dict(zip(FIELDS, counts))
        require(report.get("summary") == expected, f"summary mismatch: {name}")
        results.append({"fixture": name, "fixture_sha256": digest(path.read_bytes()),
                        "report_sha256": digest(a.stdout), "expected_exit": rc,
                        "actual_exit": a.returncode, "summary": expected})
    return {"schema": "verifaudit-public-session-bench/v1", "synthetic_only": True,
            "cases": results, "passed": len(results), "live_provider_calls": 0}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
