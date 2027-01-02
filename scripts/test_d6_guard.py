#!/usr/bin/env python3
"""Isolated positive/negative black-box tests for the D6 guard."""
from __future__ import annotations
import os, subprocess, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / "scripts" / "d6_guard.py"

def git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

def fixture(changes: dict[str, str | None]) -> tuple[tempfile.TemporaryDirectory, Path]:
    tmp = tempfile.TemporaryDirectory(); repo = Path(tmp.name)
    git(repo, "init", "-b", "main")
    git(repo, "config", "user.email", "d6-test@example.invalid")
    git(repo, "config", "user.name", "D6 isolated test")
    seeds = {
      "backend/radar/streams/stream_engine.py": "def publish(self, event):\n    return event\n",
      "backend/radar/quality/origin.py": "ORIGIN = 'ADAPTER_REQUIRED'\n",
      "backend/tests/test_unit_05.py": "def test_stream():\n    assert True\n",
      "backend/migrations/001_initial.sql": "CREATE TABLE safe(id INTEGER);\n",
    }
    for name, content in seeds.items():
        p=repo/name; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(content,encoding="utf-8")
    git(repo,"add","."); git(repo,"commit","-m","baseline"); git(repo,"switch","-c","candidate")
    for name, content in changes.items():
        p=repo/name
        if content is None:
            p.unlink()
        else:
            p.parent.mkdir(parents=True,exist_ok=True); p.write_text(content,encoding="utf-8")
    git(repo,"add","-A"); git(repo,"commit","-m","fixture change")
    return tmp,repo

def run_case(name, changes, expected, code, auto=False):
    tmp,repo=fixture(changes)
    try:
        args=[os.environ.get("PYTHON","python"),str(GUARD),"--base","main"]
        args.append("--a0a-if-governance-only" if auto else "--a0a")
        r=subprocess.run(args,
          cwd=repo,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if r.returncode!=code or expected not in r.stdout:
            raise AssertionError(f"{name}: expected exit={code} and {expected!r}; got {r.returncode}\n{r.stdout}")
        print(f"PASS {name}: exit={r.returncode}; rule={expected}")
    finally: tmp.cleanup()

def main():
    stream="backend/radar/streams/stream_engine.py"
    reviewed_dependency = """## Review: backend/requirements.txt
Decision: APPROVED
Cost impact: ZERO
Owner authorization: Project-wide implementation delegation
Security evidence: audit
Compatibility evidence: CI required
Rollback: do not merge on failure
"""
    cases=[
      ("positive-governance",{"docs/proof.md":"evidence\n"},"D6 PASS",0),
      ("auto-governance-scope",{"docs/proof.md":"evidence\\n"},"A0a scope: governance-only paths",0,True),
      ("auto-general-pr-scope",{"docs/proof.md":"evidence\\n",stream:"def publish(self, event):\\n    return event\\n"},"A0a scope: not applied; PR includes non-governance paths",0,True),
      ("positive-agent-charter",{"AGENTS.md":"governance contract\n"},"D6 PASS",0),
      ("positive-a0b-trigger-workflow",{".github/workflows/a0b-http-status-policy.yml":"name: A0b\n"},"D6 PASS",0),
      ("positive-a0c-trigger-workflow",{".github/workflows/a0c-source-provenance.yml":"name: A0c\n"},"D6 PASS",0),
      ("negative-delete-function",{stream:""}, "D6-A0A-01",1),
      ("negative-change-signature",{stream:"def publish(self, event, force=False):\n    return event\n"},"D6-A0A-01",1),
      ("negative-weaken-origin",{"backend/radar/quality/origin.py":"ORIGIN = 'LIVE'\n"},"D6-A0A-01",1),
      ("negative-weaken-test",{"backend/tests/test_unit_05.py":"def test_stream():\n    assert True or True\n"},"D6-A0A-01",1),
      ("negative-dependency-manifest",{"backend/requirements.txt":"new-package==1.0\n"},"D6-02",1),
      ("positive-reviewed-dependency-manifest",{
          "backend/requirements.txt":"existing-package==2.0\\n",
          "docs/DEPENDENCY-REVIEW.md":reviewed_dependency,
      },"D6 PASS",0,True),
      ("negative-incomplete-dependency-review",{
          "backend/requirements.txt":"existing-package==2.0\\n",
          "docs/DEPENDENCY-REVIEW.md":"## Review: backend/requirements.txt\\nDecision: APPROVED\\n",
      },"D6-02",1,True),
      ("negative-protected-migration",{"backend/migrations/001_initial.sql":"-- changed\n"},"D6-03",1),
      ("negative-secret-assignment",{"docs/leak.md":"EXCHANGE_"+"API_KEY = "+repr("AbCdEfGhIjKlMnOpQrStUvWx")+"\n"},"D6-04",1),
      ("negative-keyed-url",{"docs/url.md":"https://example.invalid/data?"+"api_key="+"AbCdEfGhIjKlMnOpQrStUvWx"+"\n"},"D6-05",1),
    ]
    for c in cases: run_case(*c)
    print(f"D6 SELF-TEST PASS: {len(cases)} isolated cases")
if __name__=="__main__": main()
