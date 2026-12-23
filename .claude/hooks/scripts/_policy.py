"""Deterministic command / file policy shared by PreToolUse and PermissionRequest hooks."""
from __future__ import annotations

import fnmatch
import os
import re
import shlex
import subprocess
from pathlib import Path

import _lib as L

# Commands the Stop hook / `sdlc evidence` may run from project config (defence against planted commands).
ALLOWED_RUNNER = re.compile(
    r"^(\./)?(mvnw?|gradlew?|npm|pnpm|yarn|pytest|python3? -m (pytest|unittest|ruff|mypy|compileall)|ruff|tox|go (test|vet|build)|"
    r"dotnet (test|build)|make (test|build|check|verify)|cargo (test|build|check)|docker (build|compose config)|"
    r"python3? scripts/(sdlc|validate-framework)|\./scripts/(sdlc|validate-framework)|python3? \.claude/skills/[\w-]+/scripts/[\w.\-]+|"
    r"actionlint|yamllint|trivy|gitleaks|osv-scanner|pip-audit|govulncheck)\b")


def _protected_branches() -> list[str]:
    raw = os.environ.get("SDLC_PROTECTED_BRANCHES", "main,master,develop,release/*,production")
    return [b.strip() for b in raw.split(",") if b.strip()]


def _branch_protected(name: str) -> bool:
    name = name.replace("refs/heads/", "").lstrip("+")
    return any(fnmatch.fnmatch(name, p) for p in _protected_branches())


def _current_branch(cwd: str | None) -> str | None:
    try:
        out = subprocess.run(["git", "symbolic-ref", "--short", "-q", "HEAD"], cwd=cwd or None,
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=3)
        return out.stdout.strip() or None
    except Exception:
        return None


def _push_targets_protected(segment: str, cwd: str | None) -> str | None:
    try:
        toks = shlex.split(segment)
    except ValueError:
        return None
    if "push" not in toks:
        return None
    args = [t for t in toks[toks.index("push") + 1:] if not t.startswith("-")]
    refspecs = args[1:] if len(args) > 1 else []
    if not refspecs:
        cur = _current_branch(cwd)
        return cur if cur and _branch_protected(cur) else None
    for spec in refspecs:
        dst = spec.split(":")[-1]
        if dst == "HEAD":
            dst = _current_branch(cwd) or ""
        if dst and _branch_protected(dst):
            return dst
    return None


def split_segments(command: str) -> list[str]:
    parts = re.split(r"&&|\|\||;|\n", command)
    return [p.strip() for p in parts if p.strip()]


def evaluate_command(command: str, cwd: str | None = None):
    """Return (decision, rule_id, reason) with decision 'deny'|'ask', or None when no rule matches."""
    policy = L.load_config("security/command-policy.json")
    if not policy:
        return ("ask", "policy-missing", "Command policy file missing or unreadable; confirm manually")
    command = re.sub(r"\bgit\s+((-C|-c|--git-dir|--work-tree|--namespace)[=\s]\S+\s+|--?[\w-]+\s+)+(?=(push|reset|clean|checkout|restore|branch|stash|merge|rebase|tag|cherry-pick)\b)", "git ", command)
    candidates = [command] + split_segments(command)
    for rule in policy.get("deny", []):
        rx = re.compile(rule["regex"], re.IGNORECASE)
        if any(rx.search(c) for c in candidates):
            return ("deny", rule["id"], rule["reason"])
    for seg in split_segments(command):
        if re.search(r"\bgit\s+push\b", seg):
            target = _push_targets_protected(seg, cwd)
            if target:
                return ("deny", "push-protected-branch",
                        f"Pushing to protected branch '{target}' is not allowed; open a pull request instead")
    for rule in policy.get("ask", []):
        rx = re.compile(rule["regex"], re.IGNORECASE)
        if any(rx.search(c) for c in candidates):
            return ("ask", rule["id"], rule["reason"])
    if L.find_secrets(command):
        return ("deny", "secret-in-command", "Command contains what looks like a credential")
    return None


def evaluate_file(root: Path, tool: str, file_path: str, content: str = ""):
    rel = L.rel_path(root, file_path)
    if tool == "Read":
        pat = L.is_protected(rel, "deny_read")
        if pat:
            return ("deny", "protected-read", f"'{rel}' matches protected pattern '{pat}' (credentials/secrets)")
        return None
    pat = L.is_protected(rel, "deny_write")
    if pat:
        return ("deny", "protected-write", f"'{rel}' matches protected pattern '{pat}'")
    hits = L.find_secrets(content)
    if hits:
        return ("deny", "secret-in-content",
                "Content appears to contain a credential (" + ", ".join(sorted(set(hits))) +
                "); use an environment variable and .env.example instead")
    pat = L.is_protected(rel, "ask_write")
    if pat:
        return ("ask", "sensitive-config", f"'{rel}' is framework/security configuration ('{pat}'); human confirmation required")
    return None


def tool_content(tool: str, tool_input: dict) -> str:
    if tool == "Write":
        return tool_input.get("content", "") or ""
    if tool == "Edit":
        return tool_input.get("new_string", "") or ""
    if tool == "MultiEdit":
        return "\n".join((e.get("new_string") or "") for e in tool_input.get("edits", []) if isinstance(e, dict))
    if tool == "NotebookEdit":
        return tool_input.get("new_source", "") or ""
    return ""


def tool_path(tool_input: dict) -> str:
    return tool_input.get("file_path") or tool_input.get("notebook_path") or ""
