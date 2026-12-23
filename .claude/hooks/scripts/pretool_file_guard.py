#!/usr/bin/env python3
"""PreToolUse(Read|Write|Edit|MultiEdit|NotebookEdit): protect sensitive files and block secret writes."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _lib as L
import _policy as P


def main() -> int:
    data, ok = L.read_input()
    root = L.project_root(data)
    if not ok:
        L.audit(root, "hook_error", hook="pretool_file_guard", error="invalid_json_input")
        sys.stderr.write("pretool_file_guard: invalid JSON input\n")
        return 1
    tool = data.get("tool_name", "")
    tin = data.get("tool_input") or {}
    path = P.tool_path(tin)
    if not path:
        return 0
    try:
        verdict = P.evaluate_file(root, tool, path, P.tool_content(tool, tin))
    except Exception as exc:
        verdict = ("ask", "guard-internal-error", f"File safety check failed internally ({type(exc).__name__})")
    if verdict is None:
        return 0
    decision, rule, reason = verdict
    rel = L.rel_path(root, path)
    if L.dry_run():
        L.audit(root, "dry_run_would_" + decision, hook="pretool_file_guard", rule=rule, tool=tool, path=rel)
        return 0
    L.audit(root, "file_" + decision, session_id=data.get("session_id"), agent=data.get("agent_type"),
            rule=rule, tool=tool, path=rel)
    L.pretool_decision(decision, f"[{rule}] {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
