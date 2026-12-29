"""Negative controls for the public inventory and closed corpus schema."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verify_public import validate


def update_index(root, rel):
    path = root / "public_files.sha256"
    lines = path.read_text().splitlines()
    h = hashlib.sha256((root / rel).read_bytes()).hexdigest()
    new = [f"{h}  {rel}" if line.endswith("  " + rel) else line for line in lines]
    path.write_text("\n".join(new) + "\n")


class PublicTests(unittest.TestCase):
    def test_exact_projection(self):
        self.assertEqual(validate(ROOT)["case_files"], 198)

    def scenario(self, modify):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "bench"
            shutil.copytree(ROOT, root)
            modify(root)
            with self.assertRaises(ValueError):
                validate(root)

    def test_unlisted_report(self):
        self.scenario(lambda p: (p / "report.json").write_text("{}"))

    def test_unlisted_log_even_with_hash(self):
        def mutate(p):
            path = p / "corpus/sources/c09af509c20/other.log"
            path.write_text("nonpublic log")
            with (p / "public_files.sha256").open("a") as f:
                f.write(hashlib.sha256(path.read_bytes()).hexdigest() + "  " +
                        path.relative_to(p).as_posix() + "\n")
        self.scenario(mutate)

    def test_symlink(self):
        def mutate(p):
            path = p / "corpus/sources/c09af509c20/ci.log"
            path.unlink()
            path.symlink_to(p / "README.md")
        self.scenario(mutate)

    def test_changed_byte(self):
        self.scenario(lambda p: (p / "corpus/sources/c09af509c20/ci.log").write_text("changed"))

    def test_duplicate_index_path(self):
        def mutate(p):
            idx = p / "public_files.sha256"
            with idx.open("a") as f:
                f.write(idx.read_text().splitlines()[0] + "\n")
        self.scenario(mutate)

    def test_traversal_manifest_even_with_hash(self):
        def mutate(p):
            rel = "corpus/manifest.visible.json"
            m = json.loads((p / rel).read_text())
            m["cases"][0]["files"]["../outside"] = "0" * 64
            (p / rel).write_text(json.dumps(m))
            update_index(p, rel)
        self.scenario(mutate)

    def test_oracle_field_even_with_rehashed_manifests(self):
        def mutate(p):
            rel = "corpus/manifest.visible.json"
            m = json.loads((p / rel).read_text())
            case_rel = "cases/" + m["cases"][0]["case_id"] + "/case.json"
            path = p / "corpus" / case_rel
            d = json.loads(path.read_text())
            d["expected"] = "approve"
            path.write_text(json.dumps(d))
            m["cases"][0]["files"][case_rel] = hashlib.sha256(path.read_bytes()).hexdigest()
            (p / rel).write_text(json.dumps(m))
            update_index(p, rel)
            update_index(p, "corpus/" + case_rel)
        self.scenario(mutate)

    def test_duplicate_case_even_with_hash(self):
        def mutate(p):
            rel = "corpus/manifest.visible.json"
            m = json.loads((p / rel).read_text())
            m["cases"].append(m["cases"][0])
            (p / rel).write_text(json.dumps(m))
            update_index(p, rel)
        self.scenario(mutate)


if __name__ == "__main__":
    unittest.main()
