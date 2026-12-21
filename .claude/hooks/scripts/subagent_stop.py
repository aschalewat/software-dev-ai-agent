#!/usr/bin/env python3
"""SubagentStop: log result; require the reply-contract block from framework specialists (once - loop safe)."""
import re, sys, os
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _lib as L

STATUS_RX = re.compile(r"^\s*STATUS:\s*(NOT_STARTED|IN_PROGRESS|BLOCKED|COMPLETED|FAILED|REQUIRES_APPROVAL)\s*$", re.M)
TASK_RX = re.compile(r"^\s*TASK_ID:\s*(T-\d+)", re.M)
DELIV_RX = re.compile(r"^\s*DELIVERABLES:\s*(.+)$", re.M)


def specialists() -> set[str]:
    d = L.FRAMEWORK_ROOT / ".claude" / "agents"
    return {p.stem for p in d.glob("*.md") if p.stem != "software-engineering-orchestrator"}


def main() -> int:
    data, ok = L.read_input()
    root = L.project_root(data)
    msg = data.get("last_assistant_message", "") or ""
    st = STATUS_RX.findall(msg)
    status = st[-1] if st else None
    tid = TASK_RX.findall(msg)
    dl = DELIV_RX.findall(msg)
    agent = data.get("agent_type")
    L.audit(root, "subagent_stop", session_id=data.get("session_id"), agent_id=data.get("agent_id"), agent=agent,
            status=status or "MISSING_CONTRACT", task_id=tid[-1] if tid else None,
            deliverables=dl[-1] if dl else None, chars=len(msg))
    if agent in specialists() and not status and not data.get("stop_hook_active") and not L.dry_run():
        L.emit({"decision": "block",
                "reason": "Your reply must end with the contract block: TASK_ID, STATUS "
                          "(COMPLETED|BLOCKED|FAILED|REQUIRES_APPROVAL), DELIVERABLES, EVIDENCE, OPEN_ISSUES."})
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        sys.stderr.write(f"subagent_stop error: {exc}\n")
        sys.exit(0)
