#!/usr/bin/env python3
"""Stop: (1) refuse unsupported 'production ready' claims while mandatory gates fail,
(2) flag unfinished tasks, (3) optionally run the project's real test command before stopping.

Loop safety: does nothing when stop_hook_active is true (Claude Code also caps consecutive continuations).
Only active in projects initialised with `scripts/sdlc init` (.sdlc/state/project.json exists).
"""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _lib as L
import _policy as P
import _gates

CLAIM = re.compile(r"\b(production[- ]ready|ready (for|to go to) production|release[- ]ready|ready to (release|deploy|ship))\b", re.I)
NEGATION = re.compile(r"\b(not|isn'?t|aren'?t|never|n't|cannot|can'?t|until|once|before|unless|if|when|whether|only after)\b[^.\n]{0,60}$", re.I)


def unsupported_claim(msg: str) -> bool:
    for m in CLAIM.finditer(msg):
        prefix = msg[max(0, m.start() - 70): m.start()]
        suffix = msg[m.end(): m.end() + 50]
        if re.match(r"\s*(only\s+)?(once|after|when|until|if|provided|pending|subject to)\b", suffix, re.I):
            continue  # conditional statement, not a claim
        if not NEGATION.search(prefix) and not re.search(r"(?i)(NOT_READY|READY_WITH_CONDITIONS)", msg[max(0, m.start()-20): m.end()+20]):
            return True
    return False


def block(reason: str, root, why: str) -> int:
    L.audit(root, "stop_blocked", reason=why)
    if L.dry_run():
        L.audit(root, "dry_run_would_block", hook="stop_gate", rule=why)
        return 0
    L.emit({"decision": "block", "reason": reason})
    return 0


def main() -> int:
    data, ok = L.read_input()
    root = L.project_root(data)
    if data.get("stop_hook_active"):
        return 0
    L.audit(root, "stop", session_id=data.get("session_id"))
    if not L.sdlc_active(root):
        return 0
    msg = data.get("last_assistant_message", "") or ""

    if unsupported_claim(msg):
        ev = _gates.evaluate(root)
        if not ev["production_ready"]:
            failing = [f"{g['id']} {g['name']}={g['status']}" for g in ev["gates"] if g["mandatory"] and g["status"] != "PASS"]
            return block("You stated the project is production/release ready, but mandatory quality gates have not passed: "
                         + "; ".join(failing) + ". Correct the statement or complete the gates with real evidence "
                         "(python3 scripts/sdlc gate status).", root, "unsupported_ready_claim")

    running = [t for t in L.load_tasks(root) if t["status"] == "IN_PROGRESS"]
    if running and not data.get("background_tasks"):  # in-flight subagents legitimately keep tasks open
        names = ", ".join(f"{t['task_id']}({t.get('agent')})" for t in running[:8])
        return block(f"Tasks still IN_PROGRESS in the ledger: {names}. Verify and update them "
                     "(scripts/sdlc task update ...) or report why they remain open.", root, "unfinished_tasks")

    if L.truthy(os.environ.get("SDLC_HOOK_TEST_ON_STOP")):
        marker = L.sdlc_dir(root) / "state" / "changed-files.txt"
        cmd = L.configured_command(root, "test")
        if cmd and marker.is_file() and marker.stat().st_size > 0:
            if not P.ALLOWED_RUNNER.match(cmd) or P.evaluate_command(cmd):
                L.audit(root, "test_on_stop_refused", command=cmd)
                return 0
            if L.dry_run():
                L.audit(root, "dry_run_would_run_tests", command=cmd)
                return 0
            timeout = int(os.environ.get("SDLC_TEST_TIMEOUT", "300"))
            path, rec = L.run_evidence(root, "tests-on-stop", cmd, timeout=timeout, shell=True, allowlisted=True)
            L.audit(root, "tests_on_stop", exit_code=rec["exit_code"], evidence=str(path.relative_to(root)))
            if rec["exit_code"] == 0:
                marker.write_text("", encoding="utf-8")
            else:
                return block(f"The project test command failed (exit {rec['exit_code']}). Fix the failures "
                             f"(never skip or weaken tests). Evidence: {path.relative_to(root)}\n" + rec["output_tail"][-1200:],
                             root, "tests_failing")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        sys.stderr.write(f"stop_gate error: {exc}\n")
        sys.exit(0)
