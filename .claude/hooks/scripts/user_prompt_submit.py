#!/usr/bin/env python3
"""UserPromptSubmit: block prompts that contain credentials (so they never reach the model/transcript)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _lib as L


def main():
    data, ok = L.read_input()
    root = L.project_root(data)
    prompt = data.get("prompt", "") or ""
    hits = L.find_secrets(prompt)
    L.audit(root, "user_prompt", session_id=data.get("session_id"), chars=len(prompt), secret_hits=hits or None)
    if hits:
        if L.dry_run():
            L.audit(root, "dry_run_would_block", hook="user_prompt_submit", rule=hits)
            return
        L.emit({"decision": "block",
                "reason": "Your prompt appears to contain a credential (" + ", ".join(sorted(set(hits))) +
                          "). Remove it and reference an environment variable name instead."})


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        sys.stderr.write(f"user_prompt_submit hook error: {exc}\n")
