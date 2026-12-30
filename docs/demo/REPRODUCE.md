# Reproduce the Evidence Desk

This directory is an offline public walkthrough of precomputed synthetic CLI results. It is not the private local workbench or a hosted audit service.

Run from the root of a local copy of VerifAudit Core at commit `e8ce55cb42ab5fc942a3fdff32ce0d0ab096829a` (tree `82170c4b44a938d2030270cfde6ee8ea9db62cc7`). The five outputs were produced with Python 3.14.10 on Linux CPU in a network-isolated namespace. No private logs or credentials, live-provider calls or production data. The receipts and session logs are synthetic; no command from the logs is executed.

| Case | Command | Input | Expected exit |
|---|---|---|---:|
| Stale | session-verify | fixtures/session_verify/codex-stale.jsonl | 1 |
| Verified | session-verify | fixtures/session_verify/claude-code-verified.jsonl | 0 |
| Contradicted | session-verify | fixtures/session_verify/contradicted.jsonl | 1 |
| Unbacked | session-verify | fixtures/session_verify/unbacked.jsonl | 1 |
| Receipt | receipt-verify | fixtures/receipt_bundle/clean/a-clean.json | 0 |

For example:

```sh
python -m verifaudit session-verify fixtures/session_verify/codex-stale.jsonl --format json
python -m verifaudit session-verify fixtures/session_verify/codex-stale.jsonl --format html > /tmp/verifaudit-public-report.html
```

The expected output has one stale claim and zero verified claims. Exit 1 is expected here. Compare raw byte hashes to `manifest.json`; JSON and HTML files in `reports/` are unmodified CLI stdout, and input copies in `fixtures/` match the public source byte-for-byte. Do not use the reported digest as author authentication; the task tree is not compared by receipt-verify.

The demo's typography uses Inter and DM Mono under the SIL Open Font License (notices in media/). The product tour uses original programmatically composed music and original graphical composition; the visuals explain real results, not production footage. The film's custom 3D plate is an editorial device. It is understandable without audio; optional English captions provide its sequence. No external videos, sample libraries or reference footage are embedded.

Independent local QA of this snapshot recorded 567 passing tests and 71 passing subtests, zero failures/errors/skips; JUnit SHA-256 `2da8cd7d13051162a54b69201456930e0ba971c1025e5a60c9de6394b33bf986`. The six-case synthetic benchmark passed with repeatable results and no provider calls. These are historical local runs, not hosted CI or external adoption.

No browser-side verification of a user-supplied file is performed by this static page.
