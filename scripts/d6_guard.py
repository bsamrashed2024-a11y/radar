#!/usr/bin/env python3
"""D6 change-control guard for Radar pull-request diffs.

This guard is intentionally conservative: suspicious secret-like assignments,
dependency manifest edits, and non-governance paths during A0a fail closed.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

SECRET_ASSIGNMENT = re.compile(
    r"""(?ix)
    \b(?:[A-Z0-9_]*(?:API[_-]?KEY|ACCESS[_-]?TOKEN|TOKEN|SECRET|PASSWORD|PRIVATE[_-]?KEY))\b
    \s*[:=]\s*
    ["'](?!\$\{\{)(?!\$\{)(?!<)(?!your[_-])(? !replace_me)
    [A-Za-z0-9_./+=-]{12,}["']
    """.replace("(? !replace_me)", "(?!replace_me)")
)
KEYED_URL = re.compile(
    r"(?i)https?://[^\s\"']*(?:api[_-]?key|access[_-]?token|token|secret|password)=([^&\s\"']{8,})"
)
DEPENDENCY_FILES = re.compile(
    r"(^|/)(requirements[^/]*\.txt|pyproject\.toml|Pipfile|Pipfile\.lock|poetry\.lock|package\.json|package-lock\.json)$",
    re.IGNORECASE,
)
A0A_ALLOWED = (
    "AGENTS.md",
    "docs/",
    "scripts/d6_guard.py",
    "scripts/test_d6_guard.py",
    "scripts/validate_governance.py",
    ".github/workflows/a0a-governance.yml",
    ".github/workflows/a0b-http-status-policy.yml",
    ".github/workflows/a0c-source-provenance.yml",
)


def run_git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args], check=True, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return result.stdout


def dependency_review_approved(path: str) -> bool:
    review_path = Path("docs/DEPENDENCY-REVIEW.md")
    if not review_path.is_file():
        return False
    text = review_path.read_text(encoding="utf-8")
    section_start = text.find(f"## Review: {path}")
    if section_start < 0:
        return False
    section_end = text.find("\n## ", section_start + 4)
    section = text[section_start:] if section_end < 0 else text[section_start:section_end]
    required = (
        "Decision: APPROVED",
        "Cost impact: ZERO",
        "Owner authorization: Project-wide implementation delegation",
        "Security evidence:",
        "Compatibility evidence:",
        "Rollback:",
    )
    return all(marker in section for marker in required)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="origin/main")
    parser.add_argument("--a0a", action="store_true", help="Enforce governance-only paths unconditionally")
    parser.add_argument("--a0a-if-governance-only", action="store_true", help="Enforce A0a path scope only when every changed path is governance-allowlisted")
    args = parser.parse_args()

    try:
        diff = run_git("diff", "--no-ext-diff", "--unified=0", f"{args.base}...HEAD", "--")
        changed = run_git("diff", "--name-only", f"{args.base}...HEAD", "--").splitlines()
    except subprocess.CalledProcessError as exc:
        print(f"D6 FAIL: cannot compute comparison against {args.base}: {exc.stderr.strip()}")
        return 2

    a0a_scope = args.a0a or (
        args.a0a_if_governance_only
        and bool(changed)
        and all(any(path.startswith(prefix) for prefix in A0A_ALLOWED) for path in changed)
    )

    failures: list[str] = []
    if a0a_scope:
        for path in changed:
            if not any(path.startswith(prefix) for prefix in A0A_ALLOWED):
                failures.append(f"D6-A0A-01 A0a scope violation: {path}")

    for path in changed:
        if DEPENDENCY_FILES.search(path) and not dependency_review_approved(path):
            failures.append(f"D6-02 Dependency manifest changed without an approved cost/dependency review: {path}")
        if re.search(r"(^|/)(001|002|003|004)[^/]*\.sql$", path, re.IGNORECASE):
            failures.append(f"D6-03 Protected migration 001–004 changed: {path}")

    for line_number, line in enumerate(diff.splitlines(), start=1):
        if not line.startswith("+") or line.startswith("+++"):
            continue
        added = line[1:]
        if SECRET_ASSIGNMENT.search(added):
            failures.append(f"D6-04 Possible hard-coded secret in diff line {line_number}")
        if KEYED_URL.search(added):
            failures.append(f"D6-05 Possible credential-bearing URL in diff line {line_number}")

    if failures:
        print("D6 FAIL")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("D6 PASS")
    print(f"Compared: {args.base}...HEAD")
    print(f"Changed files: {len(changed)}")
    print("Secret scan: no matching hard-coded credentials in added lines")
    print("Dependency manifests: unchanged or explicitly reviewed")
    print("Protected migrations 001–004: unchanged")
    if a0a_scope:
        print("A0a scope: governance-only paths")
    elif args.a0a_if_governance_only:
        print("A0a scope: not applied; PR includes non-governance paths")
    return 0


if __name__ == "__main__":
    sys.exit(main())
