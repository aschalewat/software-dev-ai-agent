#!/usr/bin/env python3
"""PermissionRequest: defence in depth. Denies requests that violate hard policy; NEVER auto-allows.
Anything not matched is left to the normal permission dialog (no output)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _lib as L
import _policy as P


def main() -> int:
    data, ok = L.read_input()
    root = L.project_root(data)
    if not ok:
        return 1
    tool = data.get("tool_name", "")
    tin = data.get("tool_input") or {}
    verdict = None
    try:
        if tool == "Bash":
            verdict = P.evaluate_command(tin.get("command", "") or "", data.get("cwd"))
        elif tool in ("Read", "Write", "Edit", "MultiEdit", "NotebookEdit") and P.tool_path(tin):
            verdict = P.evaluate_file(root, tool, P.tool_path(tin), P.tool_content(tool, tin))
    except Exception:
        verdict = None  # leave to the dialog
    L.audit(root, "permission_request", session_id=data.get("session_id"), tool=tool,
            agent=data.get("agent_type"), policy=(verdict[1] if verdict else None))
    if verdict and verdict[0] == "deny" and not L.dry_run():
        L.emit({"hookSpecificOutput": {"hookEventName": "PermissionRequest",
                                       "decision": {"behavior": "deny", "message": f"[{verdict[1]}] {verdict[2]}"}}})
    return 0


if __name__ == "__main__":
    sys.exit(main())
