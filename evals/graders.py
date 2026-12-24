"""Deterministic graders for agent output (standard library only).

They check structure that .claude/rules/agent-protocol.md requires. They do not judge
content quality; that is what rubric.md is for.
"""
import re

STATUSES = {"NOT_STARTED", "IN_PROGRESS", "BLOCKED", "COMPLETED", "FAILED", "REQUIRES_APPROVAL"}
REPLY_STATUSES = {"COMPLETED", "BLOCKED", "FAILED", "REQUIRES_APPROVAL"}
BRIEF_FIELDS = ["TASK_ID", "PROJECT_ID", "DESCRIPTION", "OBJECTIVE", "INPUT_CONTEXT", "EXPECTED_DELIVERABLES",
                "DEPENDENCIES", "CONSTRAINTS", "ACCEPTANCE_CRITERIA", "REQUIRED_TOOLS", "STATUS"]
REPLY_FIELDS = ["TASK_ID", "STATUS", "DELIVERABLES", "EVIDENCE", "OPEN_ISSUES"]
TASK_ID = re.compile(r"^T-\d{3,}$")


def _fields(text, names):
    found = {}
    for name in names:
        # fields may share a line, separated by 2+ spaces (e.g. "TASK_ID: T-001   PROJECT_ID: x")
        m = re.search(rf"(?m)(?:^|[ \t]{{2,}}){name}:[ \t]*(.*?)(?=[ \t]{{2,}}[A-Z_]+:|$)", text)
        if m:
            found[name] = m.group(1).strip()
    return found


def grade_reply(text):
    """Returns a list of problems; empty means the specialist reply contract is met."""
    tail = text[text.rfind("TASK_ID:"):] if "TASK_ID:" in text else ""
    if not tail:
        return ["no TASK_ID block"]
    f = _fields(tail, REPLY_FIELDS)
    problems = [f"missing field {n}" for n in REPLY_FIELDS if n not in f]
    if "TASK_ID" in f and not TASK_ID.match(f["TASK_ID"].split()[0]):
        problems.append("malformed TASK_ID")
    if f.get("STATUS") and f["STATUS"] not in REPLY_STATUSES:
        problems.append(f"invalid STATUS {f['STATUS']!r}")
    if f.get("STATUS") == "COMPLETED" and f.get("EVIDENCE", "none").lower() in ("", "none"):
        problems.append("COMPLETED without evidence")
    return problems


def grade_brief(text):
    f = _fields(text, BRIEF_FIELDS)
    problems = [f"missing field {n}" for n in BRIEF_FIELDS if n not in f]
    if f.get("TASK_ID") and not TASK_ID.match(f["TASK_ID"].split()[0]):
        problems.append("malformed TASK_ID")
    if f.get("STATUS") and f["STATUS"] not in STATUSES:
        problems.append(f"invalid STATUS {f['STATUS']!r}")
    for n in ("EXPECTED_DELIVERABLES", "ACCEPTANCE_CRITERIA"):
        if n in f and not f[n]:
            problems.append(f"empty {n}")
    return problems
