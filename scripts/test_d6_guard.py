#!/usr/bin/env python3
"""Black-box positive/negative tests for scripts/d6_guard.py."""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / "scripts" / "d6_guard.py"


def git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def fixture(changes: dict[str, str]) -> tuple[tempfile.TemporaryDirectory, Path]:
    tmp = tempfile.TemporaryDirectory()
    repo = Path(tmp.name)
    git(repo, "init", "-b", "main")
    git(repo, "config", "user.email", "d6-test@example.invalid")
    git(repo, "config", "user.name", "D6 isolated test")
    (repo / "README.md").write_text("baseline\n", encoding="utf-8")
    git(repo, "add", "README.md")
    git(repo, "commit", "-m", "baseline")
    git(repo, "switch", "-c", "candidate")
    for name, content in changes.items():
        target = repo / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    git(repo, "add", ".")
    git(repo, "commit", "-m", "fixture change")
    return tmp, repo


def run_case(name: str, changes: dict[str, str], expected: str, expected_code: int) -> None:
    tmp, repo = fixture(changes)
    try:
        result = subprocess.run(
            [os.environ.get("PYTHON", "python"), str(GUARD), "--base", "main", "--a0a"],
            cwd=repo, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        if result.returncode != expected_code or expected not in result.stdout:
            raise AssertionError(
                f"{name}: expected exit={expected_code} and {expected!r}; "
                f"got exit={result.returncode}\n{result.stdout}"
            )
        print(f"PASS {name}: exit={result.returncode}; matched={expected}")
    finally:
        tmp.cleanup()


def main() -> None:
    cases = [
        ("positive-governance", {"docs/proof.md": "evidence\n"}, "D6 PASS", 0),
        ("negative-production-scope", {"backend/radar/quality/origin.py": "# intentional fixture\n"}, "A0a scope violation", 1),
        ("negative-dependency-manifest", {"backend/requirements.txt": "new-package==1.0\n"}, "Dependency manifest changed", 1),
        ("negative-protected-migration", {"backend/migrations/001_initial.sql": "-- fixture\n"}, "Protected migration 001–004 changed", 1),
        ("negative-secret-assignment", {"docs/leak.md": "EXCHANGE_" + "API_KEY = " + repr("AbCdEfGhIjKlMnOpQrStUvWx") + "\\n"}, "Possible hard-coded secret", 1),
        ("negative-keyed-url", {"docs/url.md": "https://example.invalid/data?" + "api_key=" + "AbCdEfGhIjKlMnOpQrStUvWx" + "\\n"}, "Possible credential-bearing URL", 1),
    ]
    for case in cases:
        run_case(*case)
    print(f"D6 SELF-TEST PASS: {len(cases)} isolated cases")


if __name__ == "__main__":
    main()
