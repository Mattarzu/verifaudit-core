# VerifAudit · offline synthetic benchmark

This is a small, versioned collection of artificial input scenarios and an executable benchmark of the existing VerifAudit session verifier. It contains only synthetic material. It neither measures model-provider accuracy nor shows real user or production adoption.

From the repository root, with Python 3.11+:

```sh
python3 -B bench/verify_public.py
python3 -B bench/run_session_bench.py
python3 -B -m unittest discover -s bench/tests
```

Run in a network-isolated environment. No provider keys or paid calls are needed. Results go to stdout; retain any logs outside the repository. The six existing session fixtures exercise the actual CLI. Two have expected exit 0; four intentionally have expected exit 1 because evidence is stale, unbacked, contradicted or tampered. A matching exit 1 is a successful benchmark check. Every fixture is run twice and the JSON must match byte for byte.

The separate `corpus/` inventory contains 30 synthetic, input-only scenarios and six synthetic CI logs with SHA-256 manifests, not private labels or held-out scoring. Its version 2 case metadata is limited to case identity, contract, function, synthetic flag and optional visible fixture references. No result for a model or a blind test is claimed. The integrity checker pins the exact file allowlist and rejects unexpected files, paths, symlinks, hidden result files and reserved oracle keys. SHA-256 checks establish byte identity relative to the manifest, not provenance or authorship.

See PROVENANCE.md for scope and rights review.
