#!/usr/bin/env python3
"""PreToolUse(Write|Edit|...) scoped to one agent: usage `pretool_path_scope.py <allowed-prefix>...`.

Enforces least privilege per agent role (e.g. the code reviewer may only write docs/reviews/).
Only the listed prefixes are writable: ledger/gate/evidence state (.sdlc/) is changed exclusively through scripts/sdlc
(also protected by pretool_file_guard). Paths outside the project, `..` traversal and symlink escapes are denied.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _lib as L
import _policy as P


def main(argv) -> int:
    data, ok = L.read_input()
    root = L.project_root(data)
    if not ok:
        L.audit(root, "hook_error", hook="pretool_path_scope", error="invalid_json_input")
        sys.stderr.write("pretool_path_scope: invalid JSON input\n")
        return 1
    path = P.tool_path(data.get("tool_input") or {})
    if not path:
        return 0
    rel = L.rel_path(root, path)
    allowed = list(argv)
    inside = not os.path.isabs(rel) and not rel.startswith("..")
    if inside and any(rel.startswith(a) for a in allowed):
        return 0
    reason = (f"[path-scope] agent '{data.get('agent_type') or 'unknown'}' may write only: "
              + ", ".join(argv) + f". Refused: {rel}. Report the need to the orchestrator.")
    if L.dry_run():
        L.audit(root, "dry_run_would_deny", hook="pretool_path_scope", path=rel, agent=data.get("agent_type"))
        return 0
    L.audit(root, "scope_deny", agent=data.get("agent_type"), path=rel, allowed=allowed)
    L.pretool_decision("deny", reason)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
