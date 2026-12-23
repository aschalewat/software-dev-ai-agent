#!/usr/bin/env python3
"""PostToolUse(Write|Edit): auto-format (SDLC_HOOK_FORMAT=1, default) and optionally lint (SDLC_HOOK_LINT=1)
the edited file using a formatter that is ALREADY installed. Nothing is installed or downloaded.
Dry-run: logs the command only. Every subprocess has a timeout; failures never block the session."""
import shutil, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _lib as L
import _policy as P

TIMEOUT = 30


def _local_bin(root, name):
    cand = os.path.join(str(root), "node_modules", ".bin", name)
    return cand if os.path.exists(cand) else shutil.which(name)


def format_cmd(root, ext, path):
    if ext == ".py":
        if shutil.which("ruff"):
            return ["ruff", "format", path]
        if shutil.which("black"):
            return ["black", "-q", path]
    elif ext in (".js", ".jsx", ".ts", ".tsx", ".css", ".scss", ".json", ".yml", ".yaml") and not path.endswith("package-lock.json"):
        pr = _local_bin(root, "prettier")
        if pr:
            return [pr, "--write", path]
    elif ext == ".java":
        g = shutil.which("google-java-format")
        if g:
            return [g, "--replace", path]
    elif ext == ".go" and shutil.which("gofmt"):
        return ["gofmt", "-w", path]
    return None


def lint_cmd(root, ext, path):
    if ext == ".py" and shutil.which("ruff"):
        return ["ruff", "check", "--no-fix", path]
    if ext in (".js", ".jsx", ".ts", ".tsx"):
        es = _local_bin(root, "eslint")
        if es:
            return [es, path]
    if ext == ".go" and shutil.which("go"):
        return ["go", "vet", path]
    return None


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TIMEOUT)


def main() -> int:
    data, ok = L.read_input()
    root = L.project_root(data)
    if not ok:
        return 1
    path = P.tool_path(data.get("tool_input") or {})
    if not path or not os.path.isfile(path):
        return 0
    rel = L.rel_path(root, path)
    if rel.startswith(".claude/") or rel.startswith(".sdlc/") or rel.startswith(".."):
        return 0
    ext = os.path.splitext(path)[1].lower()
    notes = []
    if L.truthy(os.environ.get("SDLC_HOOK_FORMAT"), True):
        cmd = format_cmd(root, ext, path)
        if cmd:
            if L.dry_run():
                L.audit(root, "dry_run_would_format", path=rel, tool=cmd[0])
            else:
                try:
                    r = run(cmd, str(root))
                    L.audit(root, "formatted", path=rel, tool=cmd[0], exit_code=r.returncode)
                except Exception as exc:
                    L.audit(root, "format_error", path=rel, tool=cmd[0], error=type(exc).__name__)
    if L.truthy(os.environ.get("SDLC_HOOK_LINT")):
        cmd = lint_cmd(root, ext, path)
        if cmd:
            if L.dry_run():
                L.audit(root, "dry_run_would_lint", path=rel, tool=cmd[0])
            else:
                try:
                    r = run(cmd, str(root))
                    L.audit(root, "linted", path=rel, tool=cmd[0], exit_code=r.returncode)
                    if r.returncode != 0:
                        notes.append(f"Static analysis ({cmd[0]}) reported issues in {rel}:\n" +
                                     L.redact((r.stdout + r.stderr)[-1500:]))
                except Exception as exc:
                    L.audit(root, "lint_error", path=rel, tool=cmd[0], error=type(exc).__name__)
    if notes:
        L.emit({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "\n".join(notes)}})
    return 0


if __name__ == "__main__":
    if L.reentry_guard():
        sys.exit(0)
    try:
        sys.exit(main())
    except Exception as exc:
        sys.stderr.write(f"posttool_format error: {exc}\n")
        sys.exit(0)
