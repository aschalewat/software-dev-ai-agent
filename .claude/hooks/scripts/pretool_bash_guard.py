#!/usr/bin/env python3
"""PreToolUse(Bash): deterministic command safety. deny = block, ask = human decides.

Fail-safe: malformed input -> non-blocking error (exit 1, logged); internal error -> escalate with 'ask'.
Dry-run (SDLC_HOOKS_DRY_RUN=1): log the decision that WOULD be made, never block.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _lib as L
import _policy as P


def main() -> int:
    data, ok = L.read_input()
    root = L.project_root(data)
    if not ok:
        L.audit(root, "hook_error", hook="pretool_bash_guard", error="invalid_json_input")
        sys.stderr.write("pretool_bash_guard: invalid JSON input\n")
        return 1
    command = (data.get("tool_input") or {}).get("command", "") or ""
    try:
        verdict = P.evaluate_command(command, data.get("cwd"))
    except Exception as exc:
        verdict = ("ask", "guard-internal-error", f"Safety check failed internally ({type(exc).__name__}); confirm manually")
    aid = data.get("agent_type")
    if verdict is None:
        L.audit(root, "bash_allowed_by_guard", session_id=data.get("session_id"), agent=aid, command=command)
        return 0
    decision, rule, reason = verdict
    if L.dry_run():
        L.audit(root, "dry_run_would_" + decision, hook="pretool_bash_guard", rule=rule, command=command, agent=aid)
        return 0
    L.audit(root, "bash_" + decision, session_id=data.get("session_id"), agent=aid, rule=rule, command=command)
    L.pretool_decision(decision, f"[{rule}] {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
