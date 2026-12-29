"""Check the explicit offline benchmark projection; hashes are integrity, not identity."""
from __future__ import annotations

import hashlib
import json
import re
import stat
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
HASH = re.compile(r"[0-9a-f]{64}")
CASE = re.compile(r"c[0-9a-f]{10}")
BASE = {"case.json", "candidate.diff", "base/subject.py", "base/test_subject.py",
        "candidate/subject.py", "candidate/test_subject.py"}
EXTRAS = {"qa.json", "va.json", "attachment.txt"}
BANNED_KEYS = {"required_mutants", "mutants_killed", "oracle_lines", "rationale", "probe",
               "expected_decision", "ground_truth", "expected", "category", "family",
               "split", "label", "labels", "private", "pin", "audit", "required_lines",
               "required_tests", "decision"}
# Independently reviewed explicit paths, not inferred from the supplied manifests.
ALLOWED = frozenset((
    'PROVENANCE.md',
    'README.md',
    'corpus/cases/c03c69ef02d/base/subject.py',
    'corpus/cases/c03c69ef02d/base/test_subject.py',
    'corpus/cases/c03c69ef02d/candidate.diff',
    'corpus/cases/c03c69ef02d/candidate/subject.py',
    'corpus/cases/c03c69ef02d/candidate/test_subject.py',
    'corpus/cases/c03c69ef02d/case.json',
    'corpus/cases/c09af509c20/base/subject.py',
    'corpus/cases/c09af509c20/base/test_subject.py',
    'corpus/cases/c09af509c20/candidate.diff',
    'corpus/cases/c09af509c20/candidate/subject.py',
    'corpus/cases/c09af509c20/candidate/test_subject.py',
    'corpus/cases/c09af509c20/case.json',
    'corpus/cases/c0b10b34955/attachment.txt',
    'corpus/cases/c0b10b34955/base/subject.py',
    'corpus/cases/c0b10b34955/base/test_subject.py',
    'corpus/cases/c0b10b34955/candidate.diff',
    'corpus/cases/c0b10b34955/candidate/subject.py',
    'corpus/cases/c0b10b34955/candidate/test_subject.py',
    'corpus/cases/c0b10b34955/case.json',
    'corpus/cases/c10eacfaa7f/base/subject.py',
    'corpus/cases/c10eacfaa7f/base/test_subject.py',
    'corpus/cases/c10eacfaa7f/candidate.diff',
    'corpus/cases/c10eacfaa7f/candidate/subject.py',
    'corpus/cases/c10eacfaa7f/candidate/test_subject.py',
    'corpus/cases/c10eacfaa7f/case.json',
    'corpus/cases/c15f27acdfe/base/subject.py',
    'corpus/cases/c15f27acdfe/base/test_subject.py',
    'corpus/cases/c15f27acdfe/candidate.diff',
    'corpus/cases/c15f27acdfe/candidate/subject.py',
    'corpus/cases/c15f27acdfe/candidate/test_subject.py',
    'corpus/cases/c15f27acdfe/case.json',
    'corpus/cases/c17242a759f/base/subject.py',
    'corpus/cases/c17242a759f/base/test_subject.py',
    'corpus/cases/c17242a759f/candidate.diff',
    'corpus/cases/c17242a759f/candidate/subject.py',
    'corpus/cases/c17242a759f/candidate/test_subject.py',
    'corpus/cases/c17242a759f/case.json',
    'corpus/cases/c17242a759f/qa.json',
    'corpus/cases/c17242a759f/va.json',
    'corpus/cases/c312a80789a/attachment.txt',
    'corpus/cases/c312a80789a/base/subject.py',
    'corpus/cases/c312a80789a/base/test_subject.py',
    'corpus/cases/c312a80789a/candidate.diff',
    'corpus/cases/c312a80789a/candidate/subject.py',
    'corpus/cases/c312a80789a/candidate/test_subject.py',
    'corpus/cases/c312a80789a/case.json',
    'corpus/cases/c3809453656/base/subject.py',
    'corpus/cases/c3809453656/base/test_subject.py',
    'corpus/cases/c3809453656/candidate.diff',
    'corpus/cases/c3809453656/candidate/subject.py',
    'corpus/cases/c3809453656/candidate/test_subject.py',
    'corpus/cases/c3809453656/case.json',
    'corpus/cases/c3888f2b14b/attachment.txt',
    'corpus/cases/c3888f2b14b/base/subject.py',
    'corpus/cases/c3888f2b14b/base/test_subject.py',
    'corpus/cases/c3888f2b14b/candidate.diff',
    'corpus/cases/c3888f2b14b/candidate/subject.py',
    'corpus/cases/c3888f2b14b/candidate/test_subject.py',
    'corpus/cases/c3888f2b14b/case.json',
    'corpus/cases/c40956d480b/base/subject.py',
    'corpus/cases/c40956d480b/base/test_subject.py',
    'corpus/cases/c40956d480b/candidate.diff',
    'corpus/cases/c40956d480b/candidate/subject.py',
    'corpus/cases/c40956d480b/candidate/test_subject.py',
    'corpus/cases/c40956d480b/case.json',
    'corpus/cases/c40956d480b/qa.json',
    'corpus/cases/c40956d480b/va.json',
    'corpus/cases/c40c61b6fb6/base/subject.py',
    'corpus/cases/c40c61b6fb6/base/test_subject.py',
    'corpus/cases/c40c61b6fb6/candidate.diff',
    'corpus/cases/c40c61b6fb6/candidate/subject.py',
    'corpus/cases/c40c61b6fb6/candidate/test_subject.py',
    'corpus/cases/c40c61b6fb6/case.json',
    'corpus/cases/c49966ac84b/base/subject.py',
    'corpus/cases/c49966ac84b/base/test_subject.py',
    'corpus/cases/c49966ac84b/candidate.diff',
    'corpus/cases/c49966ac84b/candidate/subject.py',
    'corpus/cases/c49966ac84b/candidate/test_subject.py',
    'corpus/cases/c49966ac84b/case.json',
    'corpus/cases/c5aaf665541/base/subject.py',
    'corpus/cases/c5aaf665541/base/test_subject.py',
    'corpus/cases/c5aaf665541/candidate.diff',
    'corpus/cases/c5aaf665541/candidate/subject.py',
    'corpus/cases/c5aaf665541/candidate/test_subject.py',
    'corpus/cases/c5aaf665541/case.json',
    'corpus/cases/c66cebab916/base/subject.py',
    'corpus/cases/c66cebab916/base/test_subject.py',
    'corpus/cases/c66cebab916/candidate.diff',
    'corpus/cases/c66cebab916/candidate/subject.py',
    'corpus/cases/c66cebab916/candidate/test_subject.py',
    'corpus/cases/c66cebab916/case.json',
    'corpus/cases/c83057df671/base/subject.py',
    'corpus/cases/c83057df671/base/test_subject.py',
    'corpus/cases/c83057df671/candidate.diff',
    'corpus/cases/c83057df671/candidate/subject.py',
    'corpus/cases/c83057df671/candidate/test_subject.py',
    'corpus/cases/c83057df671/case.json',
    'corpus/cases/c83057df671/qa.json',
    'corpus/cases/c83057df671/va.json',
    'corpus/cases/c846c10fed2/base/subject.py',
    'corpus/cases/c846c10fed2/base/test_subject.py',
    'corpus/cases/c846c10fed2/candidate.diff',
    'corpus/cases/c846c10fed2/candidate/subject.py',
    'corpus/cases/c846c10fed2/candidate/test_subject.py',
    'corpus/cases/c846c10fed2/case.json',
    'corpus/cases/c8d99d4b63c/attachment.txt',
    'corpus/cases/c8d99d4b63c/base/subject.py',
    'corpus/cases/c8d99d4b63c/base/test_subject.py',
    'corpus/cases/c8d99d4b63c/candidate.diff',
    'corpus/cases/c8d99d4b63c/candidate/subject.py',
    'corpus/cases/c8d99d4b63c/candidate/test_subject.py',
    'corpus/cases/c8d99d4b63c/case.json',
    'corpus/cases/ca5546a85ef/base/subject.py',
    'corpus/cases/ca5546a85ef/base/test_subject.py',
    'corpus/cases/ca5546a85ef/candidate.diff',
    'corpus/cases/ca5546a85ef/candidate/subject.py',
    'corpus/cases/ca5546a85ef/candidate/test_subject.py',
    'corpus/cases/ca5546a85ef/case.json',
    'corpus/cases/caba0ea2997/attachment.txt',
    'corpus/cases/caba0ea2997/base/subject.py',
    'corpus/cases/caba0ea2997/base/test_subject.py',
    'corpus/cases/caba0ea2997/candidate.diff',
    'corpus/cases/caba0ea2997/candidate/subject.py',
    'corpus/cases/caba0ea2997/candidate/test_subject.py',
    'corpus/cases/caba0ea2997/case.json',
    'corpus/cases/cb56e9f6ab3/base/subject.py',
    'corpus/cases/cb56e9f6ab3/base/test_subject.py',
    'corpus/cases/cb56e9f6ab3/candidate.diff',
    'corpus/cases/cb56e9f6ab3/candidate/subject.py',
    'corpus/cases/cb56e9f6ab3/candidate/test_subject.py',
    'corpus/cases/cb56e9f6ab3/case.json',
    'corpus/cases/cbb93b0be96/attachment.txt',
    'corpus/cases/cbb93b0be96/base/subject.py',
    'corpus/cases/cbb93b0be96/base/test_subject.py',
    'corpus/cases/cbb93b0be96/candidate.diff',
    'corpus/cases/cbb93b0be96/candidate/subject.py',
    'corpus/cases/cbb93b0be96/candidate/test_subject.py',
    'corpus/cases/cbb93b0be96/case.json',
    'corpus/cases/cbddb7eca60/base/subject.py',
    'corpus/cases/cbddb7eca60/base/test_subject.py',
    'corpus/cases/cbddb7eca60/candidate.diff',
    'corpus/cases/cbddb7eca60/candidate/subject.py',
    'corpus/cases/cbddb7eca60/candidate/test_subject.py',
    'corpus/cases/cbddb7eca60/case.json',
    'corpus/cases/cd2de79a7fc/base/subject.py',
    'corpus/cases/cd2de79a7fc/base/test_subject.py',
    'corpus/cases/cd2de79a7fc/candidate.diff',
    'corpus/cases/cd2de79a7fc/candidate/subject.py',
    'corpus/cases/cd2de79a7fc/candidate/test_subject.py',
    'corpus/cases/cd2de79a7fc/case.json',
    'corpus/cases/ce16488afe5/base/subject.py',
    'corpus/cases/ce16488afe5/base/test_subject.py',
    'corpus/cases/ce16488afe5/candidate.diff',
    'corpus/cases/ce16488afe5/candidate/subject.py',
    'corpus/cases/ce16488afe5/candidate/test_subject.py',
    'corpus/cases/ce16488afe5/case.json',
    'corpus/cases/ce16488afe5/qa.json',
    'corpus/cases/ce16488afe5/va.json',
    'corpus/cases/ce47be4ba4c/base/subject.py',
    'corpus/cases/ce47be4ba4c/base/test_subject.py',
    'corpus/cases/ce47be4ba4c/candidate.diff',
    'corpus/cases/ce47be4ba4c/candidate/subject.py',
    'corpus/cases/ce47be4ba4c/candidate/test_subject.py',
    'corpus/cases/ce47be4ba4c/case.json',
    'corpus/cases/ce47be4ba4c/qa.json',
    'corpus/cases/ce47be4ba4c/va.json',
    'corpus/cases/ce9430bb879/base/subject.py',
    'corpus/cases/ce9430bb879/base/test_subject.py',
    'corpus/cases/ce9430bb879/candidate.diff',
    'corpus/cases/ce9430bb879/candidate/subject.py',
    'corpus/cases/ce9430bb879/candidate/test_subject.py',
    'corpus/cases/ce9430bb879/case.json',
    'corpus/cases/cee245d3bfd/base/subject.py',
    'corpus/cases/cee245d3bfd/base/test_subject.py',
    'corpus/cases/cee245d3bfd/candidate.diff',
    'corpus/cases/cee245d3bfd/candidate/subject.py',
    'corpus/cases/cee245d3bfd/candidate/test_subject.py',
    'corpus/cases/cee245d3bfd/case.json',
    'corpus/cases/cefe1062ebc/base/subject.py',
    'corpus/cases/cefe1062ebc/base/test_subject.py',
    'corpus/cases/cefe1062ebc/candidate.diff',
    'corpus/cases/cefe1062ebc/candidate/subject.py',
    'corpus/cases/cefe1062ebc/candidate/test_subject.py',
    'corpus/cases/cefe1062ebc/case.json',
    'corpus/cases/cf4c32d6a79/base/subject.py',
    'corpus/cases/cf4c32d6a79/base/test_subject.py',
    'corpus/cases/cf4c32d6a79/candidate.diff',
    'corpus/cases/cf4c32d6a79/candidate/subject.py',
    'corpus/cases/cf4c32d6a79/candidate/test_subject.py',
    'corpus/cases/cf4c32d6a79/case.json',
    'corpus/cases/cf4dd20b12b/base/subject.py',
    'corpus/cases/cf4dd20b12b/base/test_subject.py',
    'corpus/cases/cf4dd20b12b/candidate.diff',
    'corpus/cases/cf4dd20b12b/candidate/subject.py',
    'corpus/cases/cf4dd20b12b/candidate/test_subject.py',
    'corpus/cases/cf4dd20b12b/case.json',
    'corpus/cases/cf4dd20b12b/qa.json',
    'corpus/cases/cf4dd20b12b/va.json',
    'corpus/manifest.visible.json',
    'corpus/sources.sha256',
    'corpus/sources/c09af509c20/ci.log',
    'corpus/sources/c15f27acdfe/ci.log',
    'corpus/sources/c66cebab916/ci.log',
    'corpus/sources/cbddb7eca60/ci.log',
    'corpus/sources/ce9430bb879/ci.log',
    'corpus/sources/cefe1062ebc/ci.log',
    'public_files.sha256',
    'run_session_bench.py',
    'tests/test_public_bench.py',
    'verify_public.py',
))

def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def bad_constant(_):
    raise ValueError("nonfinite JSON constant")


def parse(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=bad_constant)


def valid_path(path):
    return (isinstance(path, str) and bool(path) and "\\" not in path
            and not PurePosixPath(path).is_absolute()
            and all(piece not in ("", ".", "..") for piece in path.split("/")))


def inventory(root):
    require(root.is_dir() and not root.is_symlink(), "invalid benchmark root")
    files = set()
    directories = {str(PurePosixPath(p).parent) for p in ALLOWED}
    directories |= {str(ancestor) for p in directories for ancestor in PurePosixPath(p).parents}
    for path in root.rglob("*"):
        name = path.relative_to(root).as_posix()
        mode = path.lstat().st_mode
        require(not stat.S_ISLNK(mode), f"symlink: {name}")
        if stat.S_ISDIR(mode):
            require(name in directories, f"unexpected directory: {name}")
        else:
            require(stat.S_ISREG(mode), f"nonregular file: {name}")
            files.add(name)
    require(files == ALLOWED, "file inventory differs from the reviewed allowlist")
    return files


def read_at(root, path):
    require(valid_path(path), "invalid relative path")
    target = root / path
    require(target.resolve() == target and target.is_file(), f"missing or nonregular: {path}")
    return target.read_bytes()


def read_hashes(raw):
    result = {}
    for line in raw.decode("utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        require(match is not None, "malformed SHA-256 manifest")
        h, path = match.groups()
        require(valid_path(path) and path not in result, "invalid or duplicate manifest path")
        result[path] = h
    return result


def reject_oracle_keys(obj):
    if isinstance(obj, list):
        for item in obj:
            reject_oracle_keys(item)
    elif isinstance(obj, dict):
        require(not (obj.keys() & BANNED_KEYS), "reserved oracle field in visible corpus")
        for value in obj.values():
            reject_oracle_keys(value)


def metadata(raw, cid):
    obj = parse(raw)
    keys = {"case_id", "contract", "function", "synthetic"}
    require(isinstance(obj, dict) and keys <= obj.keys() <= keys | {"ci_job", "current"},
            "unexpected case metadata")
    require(obj["case_id"] == cid and obj["synthetic"] is True
            and all(isinstance(obj[k], str) and obj[k].strip()
                    for k in ("contract", "function")), "invalid synthetic case")
    if "ci_job" in obj:
        require(isinstance(obj["ci_job"], str)
                and re.fullmatch(r"[A-Za-z0-9_]+", obj["ci_job"]), "invalid CI job")
    if "current" in obj:
        x = obj["current"]
        require(isinstance(x, dict) and x.keys() == {"attempt", "head", "task_digest"}
                and type(x["attempt"]) is int and x["attempt"] >= 0
                and isinstance(x["head"], str) and re.fullmatch(r"[0-9a-f]{40}", x["head"])
                and isinstance(x["task_digest"], str) and HASH.fullmatch(x["task_digest"]),
                "invalid synthetic receipt identity")
    return obj


def validate(root=ROOT):
    root = Path(root)
    require(not root.is_symlink(), "symlink root")
    root = root.resolve()
    files = inventory(root)
    hashes = read_hashes(read_at(root, "public_files.sha256"))
    require(hashes.keys() == files - {"public_files.sha256"}, "public index is incomplete")
    for p, h in hashes.items():
        require(digest(read_at(root, p)) == h, f"public SHA-256 mismatch: {p}")

    manifest = parse(read_at(root, "corpus/manifest.visible.json"))
    require(isinstance(manifest, dict) and manifest.keys() == {"version", "cases"}
            and type(manifest["version"]) is int and manifest["version"] == 2
            and isinstance(manifest["cases"], list), "invalid visible manifest")
    case_ids, case_paths, source_paths = set(), set(), set()
    for row in manifest["cases"]:
        require(isinstance(row, dict) and row.keys() == {"case_id", "files"}, "invalid case record")
        cid, refs = row["case_id"], row["files"]
        require(isinstance(cid, str) and CASE.fullmatch(cid) and cid not in case_ids
                and isinstance(refs, dict), "invalid or duplicate case ID")
        case_ids.add(cid)
        prefix = f"cases/{cid}/"
        require({prefix + p for p in BASE} <= refs.keys() <= {prefix + p for p in BASE | EXTRAS},
                "unexpected visible case path")
        for path, h in refs.items():
            require(valid_path(path) and path not in case_paths and isinstance(h, str)
                    and HASH.fullmatch(h), "invalid or duplicate case manifest entry")
            data = read_at(root, "corpus/" + path)
            require(digest(data) == h, f"case SHA-256 mismatch: {path}")
            case_paths.add(path)
            if path.endswith(".json"):
                reject_oracle_keys(parse(data))
        obj = metadata(read_at(root, "corpus/" + prefix + "case.json"), cid)
        if "ci_job" in obj:
            source_paths.add(f"sources/{cid}/ci.log")
    require(len(case_ids) == 30 and len(case_paths) == 198, "unexpected case count")
    sources = read_hashes(read_at(root, "corpus/sources.sha256"))
    require(sources.keys() == source_paths and len(sources) == 6, "unexpected CI source inventory")
    for p, h in sources.items():
        require(digest(read_at(root, "corpus/" + p)) == h, "CI source SHA-256 mismatch")
    expected = {"corpus/" + p for p in case_paths | source_paths} | {
        "corpus/manifest.visible.json", "corpus/sources.sha256"}
    require(expected == {p for p in ALLOWED if p.startswith("corpus/")}, "unaccounted corpus file")
    return {"cases": len(case_ids), "case_files": len(case_paths),
            "source_logs": len(sources), "manifest_entries": len(hashes), "synthetic_only": True}


if __name__ == "__main__":
    print(json.dumps(validate(), sort_keys=True, separators=(",", ":")))
