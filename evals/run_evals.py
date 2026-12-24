#!/usr/bin/env python3
"""Offline evals for the multi-agent framework (no model calls, no network).

Usage: python3 evals/run_evals.py [--case ID] [--json]
Exit code 0 only if every check passes.

Requires PyYAML (see requirements-dev.txt) for frontmatter parsing.
"""
import argparse, json, os, re, subprocess, sys, tempfile
from fnmatch import fnmatch
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import graders  # noqa: E402


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def frontmatter(rel):
    text = read(rel)
    end = text.index("\n---", 4)
    return yaml.safe_load(text[4:end]) or {}


def sdlc(project, *args):
    env = {**os.environ, "SDLC_ROOT": str(project), "CLAUDE_PROJECT_DIR": str(project)}
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "sdlc"), *args],
                          capture_output=True, text=True, env=env, timeout=120)


def glob_match(pattern, path):
    # "**/*.java" must also match a file at the repository root
    rx = re.escape(pattern).replace(r"\*\*/", "(?:.*/)?").replace(r"\*\*", ".*").replace(r"\*", "[^/]*")
    return re.fullmatch(rx, path) is not None


class Report:
    def __init__(self):
        self.rows = []

    def check(self, case, name, ok, detail=""):
        self.rows.append({"case": case, "check": name, "ok": bool(ok), "detail": "" if ok else detail})


def eval_routing(case, rep):
    cid = case["id"]
    src = read(case["source"])
    rep.check(cid, "example request invokes the entry skill", f"/{case['entry_skill']}" in src, f"/{case['entry_skill']} not in {case['source']}")

    skill_rel = f".claude/skills/{case['entry_skill']}/SKILL.md"
    rep.check(cid, "entry skill exists", (ROOT / skill_rel).is_file(), skill_rel)
    rep.check(cid, "workflow exists", (ROOT / case["workflow"]).is_file(), case["workflow"])
    rep.check(cid, "profile exists", (ROOT / f"config/technology-profiles/{case['profile']}.yaml").is_file(), case["profile"])
    if not (ROOT / skill_rel).is_file() or not (ROOT / case["workflow"]).is_file():
        return
    rep.check(cid, "entry skill points at the workflow", case["workflow"] in read(skill_rel), f"{case['workflow']} not referenced in {skill_rel}")

    corpus = "\n".join(read(p) for p in (skill_rel, case["workflow"], ".claude/agents/software-engineering-orchestrator.md"))
    for agent in case["expected_agents"]:
        arel = f".claude/agents/{agent}.md"
        if not (ROOT / arel).is_file():
            rep.check(cid, f"agent {agent} defined", False, arel)
            continue
        tools = str(frontmatter(arel).get("tools", ""))
        rep.check(cid, f"agent {agent} cannot spawn agents", not re.search(r"\b(Agent|Task)\b", tools), f"tools: {tools}")
        rep.check(cid, f"agent {agent} reachable from skill/workflow", agent in corpus, "not mentioned in skill, workflow or orchestrator")

    for rule in case.get("rules_must_not_load", []):
        paths = frontmatter(rule).get("paths")
        sample = case["sample_python_file"]
        ok = bool(paths) and not any(glob_match(p, sample) for p in paths)
        rep.check(cid, f"{rule} stays unloaded for {sample}", ok, f"paths={paths}")


def eval_ledger(case, rep):
    cid = case["id"]
    with tempfile.TemporaryDirectory() as d:
        proj = Path(d)
        r = sdlc(proj, "init", "--project", "eval", "--profile", case["profile"])
        rep.check(cid, "sdlc init", r.returncode == 0, r.stderr)
        for step in case["plan"]:
            args = ["task", "create", "--title", step["title"], "--agent", step["agent"]]
            if step["depends"]:
                args += ["--depends", ",".join(f"T-{n:03d}" for n in step["depends"])]
            r = sdlc(proj, *args)
            if r.returncode != 0:
                rep.check(cid, f"create task '{step['title']}'", False, r.stderr)
                return
        ready = sdlc(proj, "task", "ready").stdout
        got = set(re.findall(r"T-\d+", ready))
        rep.check(cid, "initial ready set honours dependencies", got == set(case["expected_ready_first"]), f"got {sorted(got)}")

        # complete T-001 and T-002 using real (empty-deliverable) transitions
        for tid in ("T-001", "T-002"):
            a = sdlc(proj, "task", "update", tid, "--status", "IN_PROGRESS")
            b = sdlc(proj, "task", "update", tid, "--status", "COMPLETED")
            if a.returncode or b.returncode:
                rep.check(cid, f"{tid} lifecycle", False, (a.stderr + b.stderr).strip())
                return
        got = set(re.findall(r"T-\d+", sdlc(proj, "task", "ready").stdout))
        rep.check(cid, "ready set after T-001/T-002 completed", got == set(case["expected_ready_after_1_2"]), f"got {sorted(got)}")

        g = sdlc(proj, "gate", "check")
        rep.check(cid, "gate check fails when no evidence exists", g.returncode != 0, "gate check passed with zero evidence")


def eval_graders(rep):
    manifest = json.loads((HERE / "golden" / "manifest.json").read_text(encoding="utf-8"))
    for section, grade in (("replies", graders.grade_reply), ("briefs", graders.grade_brief)):
        for name, should_pass in manifest[section].items():
            problems = grade((HERE / "golden" / name).read_text(encoding="utf-8"))
            rep.check("graders", f"{name} -> {'pass' if should_pass else 'fail'}", (not problems) == should_pass, "; ".join(problems) or "unexpectedly clean")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rep = Report()
    cases = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((HERE / "cases").glob("*.json"))]
    if a.case:
        cases = [c for c in cases if c["id"] == a.case]
        if not cases:
            print(f"unknown case {a.case}", file=sys.stderr)
            return 2
    for c in cases:
        eval_routing(c, rep)
        eval_ledger(c, rep)
    if not a.case:
        eval_graders(rep)
    failed = [r for r in rep.rows if not r["ok"]]
    if a.json:
        print(json.dumps(rep.rows, indent=2))
    else:
        for r in rep.rows:
            print(f"{'PASS' if r['ok'] else 'FAIL'}  {r['case']}: {r['check']}" + (f"  [{r['detail']}]" if r["detail"] else ""))
        print(f"\n{len(rep.rows) - len(failed)}/{len(rep.rows)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
