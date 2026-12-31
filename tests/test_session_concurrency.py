"""Regression checks for interleaved tool calls in session-verify."""
import json
import subprocess
import sys

import pytest

from verifaudit.session_verify import analyze_session


def call(call_id, command="pytest -q"):
    return {"type": "response_item", "payload": {
        "type": "function_call", "name": "exec_command", "call_id": call_id,
        "arguments": json.dumps({"cmd": command}),
    }}


def result(call_id, code=0):
    return {"type": "response_item", "payload": {
        "type": "function_call_output", "call_id": call_id, "output": f"Exit code: {code}",
    }}


def execution(phase, call_id, **fields):
    return {"type": "event_msg", "payload": {
        "type": f"exec_command_{phase}", "call_id": call_id, **fields,
    }}


CLAIM = {"type": "response_item", "payload": {
    "type": "message", "role": "assistant", "content": "All tests pass.",
}}
EDIT = {"type": "event_msg", "payload": {
    "type": "apply_patch", "patch": "*** Update File: src/app.py\n@@\n-old\n+new",
}}


def jsonl(events):
    return b"".join(json.dumps(event).encode() + b"\n" for event in events)


def audit(*events):
    report = analyze_session("session.jsonl", jsonl(events), "auto")
    return report["test_runs"], [c["status"] for c in report["claims"]]


def rejected_report(tmp_path, *events):
    path = tmp_path / "session.jsonl"
    path.write_bytes(jsonl(events))
    cli = subprocess.run(
        [sys.executable, "-m", "verifaudit", "session-verify", str(path)],
        text=True, capture_output=True, timeout=15,
    )
    assert cli.returncode == 1, cli.stderr
    return json.loads(cli.stdout)


def test_unrelated_output_cannot_verify_a_failed_test(tmp_path):
    report = rejected_report(
        tmp_path, call("tests"), result("other"), CLAIM, result("tests", 1), CLAIM,
    )
    assert [claim["status"] for claim in report["claims"]] == ["unbacked", "contradicted"]
    assert report["sessions"][0]["test_runs"] == [
        {"command": "pytest -q", "seq": 3, "outcome": "fail", "exit_code": 1},
    ]


@pytest.mark.parametrize("second", ["cargo test", "ls"])
def test_ambiguous_anonymous_result_leaves_calls_pending(second):
    runs, statuses = audit(
        call("first"), call("second", second), result(None), CLAIM, result("first", 1), CLAIM,
    )
    assert statuses == ["unbacked", "contradicted"]
    assert [run["exit_code"] for run in runs] == [1]


def test_anonymous_result_with_one_candidate_still_works():
    runs, statuses = audit(call("only"), result(None), CLAIM)
    assert statuses == ["verified"]
    assert len(runs) == 1


def test_codex_mirrored_events_do_not_consume_another_call():
    runs, statuses = audit(
        call("a"), execution("begin", "a", command=["pytest", "-q"]),
        call("b", "cargo test"),
        execution("end", "a", command=["pytest", "-q"], exit_code=0),
        result("a"), result("b", 1), CLAIM,
    )
    assert [(r["command"], r["outcome"], r["seq"]) for r in runs] == [
        ("pytest -q", "pass", 3), ("cargo test", "fail", 4),
    ]
    assert statuses == ["contradicted"]


def test_codex_events_without_function_call_and_end_without_command():
    runs, statuses = audit(
        execution("begin", "a", command=["pytest", "-q"]), CLAIM,
        execution("end", "a", exit_code=1), CLAIM,
        execution("end", "b", command=["cargo", "test"], exit_code=0), CLAIM,
        execution("end", "b", command=["cargo", "test"], exit_code=0),
    )
    assert statuses == ["unbacked", "contradicted", "verified"]
    assert [r["command"] for r in runs] == ["pytest -q", "cargo test"]


def test_pass_started_before_edit_is_stale_until_rerun():
    runs, statuses = audit(
        call("old"), EDIT, CLAIM, result("old"), CLAIM, call("new"), result("new"), CLAIM,
    )
    assert statuses == ["unbacked", "stale", "verified"]
    assert [r["seq"] for r in runs] == [4, 7]


def test_late_pass_cannot_erase_a_concurrent_failure():
    runs, statuses = audit(
        call("slow"), call("fast", "cargo test"), result("fast", 1), result("slow"), CLAIM,
        call("rerun"), result("rerun"), CLAIM,
    )
    assert statuses == ["contradicted", "verified"]
    assert [r["command"] for r in runs] == ["cargo test", "pytest -q", "pytest -q"]


def test_late_pass_does_not_invalidate_a_fresher_pass():
    _, statuses = audit(call("slow"), EDIT, call("fast"), result("fast"), result("slow"), CLAIM)
    assert statuses == ["verified"]


def claude(role, *blocks, **fields):
    return {"type": role, "message": {"role": role, "content": blocks}, **fields}


def bash(call_id, command="pytest -q"):
    return {"type": "tool_use", "id": call_id, "name": "Bash", "input": {"command": command}}


def block(call_id, text, error=False):
    return {"type": "tool_result", "tool_use_id": call_id, "content": text, "is_error": error}


DONE = claude("assistant", {"type": "text", "text": "Done."})


def test_claude_edit_result_does_not_consume_pending_test():
    edit = {"type": "tool_use", "name": "Edit", "id": "edit", "input": {"file_path": "app.py"}}
    runs, statuses = audit(
        claude("assistant", bash("test"), edit),
        claude("user", block("edit", "updated"), toolUseResult={"exit_code": 0}), DONE,
        claude("user", block("test", "1 passed")), DONE,
    )
    assert statuses == ["unbacked", "stale"]
    assert [r["seq"] for r in runs] == [4]


def test_claude_batch_respects_each_blocks_error_and_output():
    runs, statuses = audit(
        claude("assistant", bash("a"), bash("b", "cargo test")),
        claude("user", block("b", "2 passed"), block("a", "interrupted", error=True),
               toolUseResult={"exit_code": 0}), DONE,
    )
    assert [(r["command"], r["outcome"]) for r in runs] == [
        ("cargo test", "pass"), ("pytest -q", "fail"),
    ]
    assert statuses == ["contradicted"]


def poll(call_id, session_id):
    return {"type": "function_call", "name": "write_stdin", "call_id": call_id,
            "arguments": {"session_id": session_id, "chars": ""}}


def output(call_id, data):
    return {"type": "function_call_output", "call_id": call_id, "output": data}


def test_codex_partial_output_does_not_verify_until_process_finishes():
    running = "Chunk ID: abc\nProcess running with session ID 42\nOutput:\n2 passed"
    runs, statuses = audit(
        call("tests"), output("tests", running), CLAIM,
        poll("wrong", 99), result("wrong"), CLAIM,
        poll("check", 42), output("check", running), EDIT, CLAIM,
        poll("final", 42), output("final", "Process exited with code 0\nOutput:\n"), CLAIM,
        execution("end", "tests", command=["pytest", "-q"], exit_code=0),
    )
    assert statuses == ["unbacked", "unbacked", "unbacked", "stale"]
    assert runs == [{"command": "pytest -q", "seq": 6, "exit_code": 0, "outcome": "pass"}]


def test_codex_interleaved_processes_keep_original_commands():
    runs, statuses = audit(
        call("a"), output("a", {"session_id": 41, "output": "1 passed"}),
        call("b", "cargo test"), output("b", {"session_id": 42, "output": ""}),
        poll("p1", 41), poll("p2", 42), result("p2", 1), result("p1"), CLAIM,
    )
    assert statuses == ["contradicted"]
    assert [(r["command"], r["exit_code"]) for r in runs] == [("cargo test", 1), ("pytest -q", 0)]


def test_codex_shell_string_is_not_a_patch():
    shell = {"type": "function_call", "call_id": "a", "name": "exec_command", "arguments": "pytest -q"}
    report = analyze_session("session.jsonl", jsonl([shell, result("a"), CLAIM]), "auto")
    assert report["edits"] == []
    assert report["claims"][0]["status"] == "verified"


def test_claude_error_preserves_specific_exit_code():
    runs, statuses = audit(
        claude("assistant", bash("a")),
        claude("user", block("a", "interrupted", error=True), toolUseResult={"exit_code": 130}), DONE,
    )
    assert statuses == ["contradicted"]
    assert runs[0]["exit_code"] == 130


def test_numeric_zero_id_is_not_an_anonymous_result():
    runs, statuses = audit(call("test"), result(0), CLAIM, result("test", 1), CLAIM)
    assert statuses == ["unbacked", "contradicted"]
    assert [r["exit_code"] for r in runs] == [1]


def test_claude_standalone_result_uses_its_own_identifier():
    runs, statuses = audit(
        claude("assistant", bash("a"), bash("b", "cargo test")),
        claude("user", toolUseResult={"tool_use_id": "b", "exit_code": 1}), DONE,
    )
    assert statuses == ["contradicted"]
    assert [r["command"] for r in runs] == ["cargo test"]


def test_anonymous_output_cannot_close_a_yielded_process():
    runs, statuses = audit(
        call("tests"), output("tests", "Process running with session ID 42\nOutput:\n"),
        result(None), CLAIM, poll("final", 42), result("final", 1), CLAIM,
    )
    assert statuses == ["unbacked", "contradicted"]
    assert [r["exit_code"] for r in runs] == [1]


def test_partial_failure_survives_successful_poll(tmp_path):
    report = rejected_report(
        tmp_path, call("tests"),
        output("tests", "Process running with session ID 42\nOutput:\n1 failed, 2 passed"),
        poll("final", 42), result("final"), CLAIM,
    )
    assert report["claims"][0]["status"] == "contradicted"
    assert [(r["exit_code"], r["outcome"]) for r in report["sessions"][0]["test_runs"]] == [(0, "fail")]


def test_intermediate_poll_failure_stays_with_its_process():
    runs, statuses = audit(
        call("a"), output("a", {"session_id": 41, "output": ""}),
        call("b", "cargo test"), output("b", {"session_id": 42, "output": ""}),
        poll("check", 41), output("check", {"session_id": 41, "output": "1 failed"}),
        poll("done-b", 42), result("done-b"), poll("done-a", 41), result("done-a"), CLAIM,
    )
    assert [(r["command"], r["outcome"]) for r in runs] == [
        ("cargo test", "pass"), ("pytest -q", "fail"),
    ]
    assert statuses == ["contradicted"]


def test_shell_patch_heredoc_reports_deleted_test(tmp_path):
    command = "apply_patch <<'PATCH'\n*** Begin Patch\n*** Delete File: tests/test_app.py\n*** End Patch\nPATCH"
    shell = {"type": "function_call", "call_id": "patch", "name": "exec_command", "arguments": command}
    report = rejected_report(tmp_path, shell, result("patch"), call("tests"), result("tests"), CLAIM)
    assert report["claims"][0]["status"] == "verified"
    assert [(e["path"], e["action"]) for e in report["sessions"][0]["edits"]] == [("tests/test_app.py", "delete")]
    assert [(e["rule"], e["severity"]) for e in report["tamper_events"]] == [
        ("test_removed_or_disabled", "blocking"),
    ]


def test_claude_batch_uses_exit_code_only_for_matching_id(tmp_path):
    report = rejected_report(
        tmp_path, claude("assistant", bash("a"), bash("b", "cargo test")),
        claude("user", block("a", "1 passed"), block("b", "interrupted"),
               toolUseResult={"tool_use_id": "b", "exit_code": 130}), DONE,
    )
    assert report["claims"][0]["status"] == "contradicted"
    assert [(r["command"], r["outcome"], r["exit_code"]) for r in report["sessions"][0]["test_runs"]] == [
        ("pytest -q", "pass", None), ("cargo test", "fail", 130),
    ]


def test_claude_batch_metadata_cannot_clear_explicit_block_failure():
    runs, statuses = audit(
        claude("assistant", bash("a"), bash("b", "cargo test")),
        claude("user", {**block("a", "interrupted"), "exit_code": 130}, block("b", "1 passed"),
               toolUseResult={"tool_use_id": "a", "exit_code": 0}), DONE,
    )
    assert [r["exit_code"] for r in runs] == [130, None]
    assert statuses == ["contradicted"]


def test_inconclusive_end_keeps_call_for_failed_result(tmp_path):
    report = rejected_report(
        tmp_path, call("prior"), result("prior"), call("tests", "cargo test"),
        execution("end", "tests", stdout="building"), result("tests", 1), CLAIM,
    )
    assert report["claims"][0]["status"] == "contradicted"
    assert [(r["command"], r["exit_code"]) for r in report["sessions"][0]["test_runs"]] == [
        ("pytest -q", 0), ("cargo test", 1),
    ]


def test_inconclusive_end_preserves_original_start_across_edit():
    runs, statuses = audit(
        call("tests"), EDIT, execution("end", "tests", command=["pytest", "-q"]),
        result("tests"), CLAIM,
    )
    assert statuses == ["stale"]
    assert [r["outcome"] for r in runs] == ["pass"]
