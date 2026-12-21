#!/usr/bin/env python3
"""PostToolUse(Write|Edit): detect accidental secret exposure in the written file; record changed files."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _lib as L
import _policy as P

MAX_BYTES = 1_000_000


def main() -> int:
    data, ok = L.read_input()
    root = L.project_root(data)
    if not ok:
        return 1
    path = P.tool_path(data.get("tool_input") or {})
    if not path or not os.path.isfile(path) or os.path.getsize(path) > MAX_BYTES:
        return 0
    rel = L.rel_path(root, path)
    if L.sdlc_active(root):
        marker = L.sdlc_dir(root) / "state" / "changed-files.txt"
        marker.parent.mkdir(parents=True, exist_ok=True)
        with open(marker, "a", encoding="utf-8") as fh:
            fh.write(rel + "\n")
    try:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            hits = L.find_secrets(fh.read())
    except OSError:
        return 0
    if hits:
        L.audit(root, "secret_detected_in_file", path=rel, patterns=sorted(set(hits)), agent=data.get("agent_type"))
        L.emit({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext":
                f"SECURITY WARNING: {rel} appears to contain a credential ({', '.join(sorted(set(hits)))}). "
                "Remove it now, replace with an environment variable, rotate the credential if it was real, "
                "and do not commit this file."}})
    return 0


if __name__ == "__main__":
    if L.reentry_guard():
        sys.exit(0)
    try:
        sys.exit(main())
    except Exception as exc:
        sys.stderr.write(f"posttool_secret_scan error: {exc}\n")
        sys.exit(0)
