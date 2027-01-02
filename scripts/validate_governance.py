#!/usr/bin/env python3
"""Validate A0a governance artifacts and exception registration semantics."""
from __future__ import annotations
import re, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/"docs"

def table_rows(path: Path):
    lines=path.read_text(encoding="utf-8").splitlines()
    return [line for line in lines if line.startswith("|") and not re.match(r"\|\s*:?-{3,}",line)]

def exception_ids(text: str) -> set[str]:
    found=set()
    for row in table_rows_from_text(text)[1:]:
        cells=[c.strip() for c in row.strip("|").split("|")]
        if cells and re.fullmatch(r"D6-\d{3}",cells[0]): found.add(cells[0])
    return found

def table_rows_from_text(text: str):
    return [line for line in text.splitlines() if line.startswith("|") and not re.match(r"\|\s*:?-{3,}",line)]

def is_registered(exception_id: str, text: str) -> bool:
    return exception_id in exception_ids(text)

def main():
    errors=[]
    ledger=(DOCS/"EXECUTION-LEDGER.md").read_text(encoding="utf-8")
    matrix=(DOCS/"ACCEPTANCE-MATRIX.md").read_text(encoding="utf-8")
    exceptions=(DOCS/"D6-EXCEPTIONS.md").read_text(encoding="utf-8")
    lrows=table_rows(DOCS/"EXECUTION-LEDGER.md")
    mrows=table_rows(DOCS/"ACCEPTANCE-MATRIX.md")
    if len(lrows)<2 or not all(x in lrows[0] for x in ["Unit","Scope","Status at baseline","Mock","Integration","Live","Last verified","Approval Ref","Data Tier","Cost / External Dependency"]):
        errors.append("Ledger required columns missing")
    ledger_units={int(x.split("|")[1].strip()) for x in lrows[1:] if re.fullmatch(r"\s*\d+\s*",x.split("|")[1])}
    matrix_units={int(match.group(1)) for x in mrows[1:] if (match := re.match(r"\s*(\d+)\b", x.strip("|").split("|")[0]))}
    if ledger_units!=set(range(1,27)): errors.append(f"Ledger unit coverage invalid: {sorted(ledger_units)}")
    if matrix_units!=set(range(1,27)): errors.append(f"Acceptance matrix unit coverage invalid: {sorted(matrix_units)}")
    if not all(x in ledger for x in ["Mock","Integration","Live","UNVERIFIED"]): errors.append("Ledger evidence tiers missing")
    if not re.search(r"Baseline HEAD verified:\*\*\s*`[0-9a-f]{40}`",ledger): errors.append("Measured baseline SHA missing/invalid")
    if not re.search(r"Baseline commit date \(UTC\):\*\*\s*\d{4}-\d{2}-\d{2}",ledger): errors.append("Baseline date missing/invalid")
    ids=exception_ids(exceptions)
    if not ids: errors.append("No numbered exceptions registered")
    # Explicit semantic test: a registered ID is accepted; an unknown ID fails closed.
    synthetic = "| ID | Decision | Scope | Approval | Evidence | Status |\n|---|---|---|---|---|---|\n| D6-777 | fixture | isolated test | test approval | fixture evidence | Approved |\n"
    if not is_registered("D6-777", synthetic) or is_registered("D6-999", synthetic):
        errors.append("Exception allow/deny self-test failed")
    if not is_registered("D6-001", exceptions):
        errors.append("Registered exception D6-001 not recognized")
    required=["audit-baseline.md","EXECUTION-LEDGER.md","ACCEPTANCE-MATRIX.md","D6-EXCEPTIONS.md","DEPENDENCY-REVIEW.md","adr/ADR-0001-a0a-governance-baseline.md",
      "maps/PRODUCT-REQUIREMENTS-MAP.md","maps/DATA-PROVENANCE-MAP.md","maps/QUALITY-ACCEPTANCE-MAP.md"]
    for item in required:
        if not (DOCS/item).is_file(): errors.append(f"Required governance artifact missing: docs/{item}")
    if errors:
        print("GOVERNANCE VALIDATION FAIL")
        for e in errors: print(" - "+e)
        return 1
    print("GOVERNANCE VALIDATION PASS")
    print(f"Ledger units: {len(ledger_units)}/26; Acceptance units: {len(matrix_units)}/26")
    print(f"Exception self-test: registered D6-001 allowed; unregistered D6-999 rejected")
    print("Required maps: 3/3; ADR, audit baseline, ledger, matrix: present")
    return 0

if __name__=="__main__": sys.exit(main())
