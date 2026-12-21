#!/usr/bin/env python3
"""SessionEnd: audit the end of the session and refresh the readable execution report (best effort)."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _lib as L

data, _ = L.read_input()
root = L.project_root(data)
L.audit(root, "session_end", session_id=data.get("session_id"), reason=data.get("reason"))
if L.sdlc_active(root):
    L.write_json(L.sdlc_dir(root) / "state" / "last-session.json",
                 {"session_id": data.get("session_id"), "reason": data.get("reason"),
                  "ended": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
