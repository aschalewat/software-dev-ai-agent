#!/usr/bin/env python3
"""PostCompact: audit only (the summary text itself is never logged)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _lib as L

data, _ = L.read_input()
L.audit(L.project_root(data), "post_compact", session_id=data.get("session_id"), trigger=data.get("trigger"),
        summary_chars=len(data.get("compact_summary", "") or ""))
