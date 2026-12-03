"""TDD-lite tests for the Laugh-Off entry (kit: program/v1, python3.13).

One test per kit requirement, written BEFORE main.py:
  1. entry.txt is UTF-8 text of 1-200 chars, not only whitespace (gate).
  2. entry.txt is a single line (one line, read in a breath).
  3. Deterministic: two runs produce byte-identical entry.txt.
  4. main.py exits 0 and uses only the standard library.
  5. main.py writes to /output/entry.txt (OUTPUT_DIR override for local runs).
Run: python3 test_entry.py
"""
import ast
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAIN = HERE / "main.py"

FAILURES = []


def check(name, ok, detail=""):
    print(("PASS" if ok else "FAIL"), "-", name, detail)
    if not ok:
        FAILURES.append(name)


def run_main(outdir):
    env = dict(os.environ, OUTPUT_DIR=str(outdir))
    return subprocess.run(
        [sys.executable, str(MAIN)], env=env,
        capture_output=True, text=True, timeout=30,
    )


def main():
    check("main.py exists", MAIN.is_file())
    if not MAIN.is_file():
        print("FAILED: main.py missing, cannot run further tests")
        return 1

    # stdlib-only: every import must resolve inside the stdlib
    tree = ast.parse(MAIN.read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    stdlib = sys.stdlib_module_names
    check("stdlib-only imports", imported <= stdlib, f"imports={sorted(imported)}")

    with tempfile.TemporaryDirectory() as tmp:
        outdir = Path(tmp) / "out"
        r1 = run_main(outdir)
        check("exit 0 (run 1)", r1.returncode == 0, r1.stderr.strip()[:200])
        entry = outdir / "entry.txt"
        check("entry.txt written", entry.is_file())
        if not entry.is_file():
            return 1
        raw1 = entry.read_bytes()
        text = raw1.decode("utf-8")  # raises if not UTF-8
        check("UTF-8 decodable", True)
        check("1-200 chars", 1 <= len(text) <= 200, f"len={len(text)}")
        check("not only whitespace", text.strip() != "")
        check("single line", "\n" not in text.strip(), repr(text[-20:]))
        check("no leading/trailing space", text == text.strip())

        r2 = run_main(outdir)
        check("exit 0 (run 2)", r2.returncode == 0)
        raw2 = entry.read_bytes()
        check("deterministic (2 runs byte-identical)", raw1 == raw2)

    print()
    if FAILURES:
        print(f"{len(FAILURES)} FAILURES: {FAILURES}")
        return 1
    print("ALL TESTS PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
