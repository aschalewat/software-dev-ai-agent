"""Shared helpers for framework hooks and scripts/sdlc.

Design rules
- Standard library only; no network; never execute model-supplied text.
- Never log secrets: everything written to the audit log goes through redact().
- Hooks never call `claude` (no recursion). Hooks that spawn subprocesses (format, secret scan) use SDLC_HOOK_ACTIVE as a re-entry guard; security guards deliberately ignore it so it cannot be used to bypass them.
"""
from __future__ import annotations

import contextlib
import fnmatch
import json
import os
import re
import sys
import time
from pathlib import Path

FRAMEWORK_ROOT = Path(__file__).resolve().parents[3]
STATUSES = ("NOT_STARTED", "IN_PROGRESS", "BLOCKED", "COMPLETED", "FAILED", "REQUIRES_APPROVAL")
MAX_AUDIT_VALUE = 500


def truthy(value: str | None, default: bool = False) -> bool:
    if value is None or value == "":
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def dry_run() -> bool:
    return truthy(os.environ.get("SDLC_HOOKS_DRY_RUN"))


def project_root(hook_input: dict | None = None) -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR") or os.environ.get("SDLC_ROOT")
    if env:
        return Path(env).resolve()
    if hook_input and hook_input.get("cwd"):
        return Path(hook_input["cwd"]).resolve()
    return Path.cwd().resolve()


def sdlc_dir(root: Path) -> Path:
    return root / ".sdlc"


def load_json(path: Path, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, sort_keys=True)
        fh.write("\n")
    os.replace(tmp, path)


def load_config(name: str) -> dict:
    """Load config/<name> from the framework (JSON). Missing/invalid -> {}."""
    return load_json(FRAMEWORK_ROOT / "config" / name, {}) or {}


# ---------------------------------------------------------------- secrets
def _patterns():
    cfg = load_config("security/secret-patterns.json")
    pats = []
    for p in cfg.get("patterns", []):
        try:
            pats.append((p["id"], re.compile(p["regex"])))
        except (re.error, KeyError):
            continue
    return pats, [m.lower() for m in cfg.get("placeholder_markers", [])]


def find_secrets(text: str) -> list[str]:
    """Return ids of secret patterns matched by non-placeholder text."""
    if not text:
        return []
    pats, markers = _patterns()
    hits: list[str] = []
    for pid, rx in pats:
        for m in rx.finditer(text):
            if any(mark in m.group(0).lower() for mark in markers):
                continue  # placeholder judged on the matched value only, never on the surrounding line
            hits.append(pid)
            break
    return hits


def redact(text: str) -> str:
    if not text:
        return text
    pats, _ = _patterns()
    for pid, rx in pats:
        text = rx.sub(f"[REDACTED:{pid}]", text)
    return text


# ------------------------------------------------------------------ audit
def audit(root: Path, event: str, **fields) -> None:
    """Append one JSON line to .sdlc/audit/audit.jsonl. Never raises."""
    try:
        clean = {}
        for k, v in fields.items():
            if v is None:
                continue
            if isinstance(v, str):
                v = redact(v)
                if len(v) > MAX_AUDIT_VALUE:
                    v = v[:MAX_AUDIT_VALUE] + "…[truncated]"
            elif isinstance(v, (list, tuple)):
                v = [redact(x)[:MAX_AUDIT_VALUE] if isinstance(x, str) else x for x in v][:50]
            clean[k] = v
        rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "event": event, **clean}
        path = sdlc_dir(root) / "audit" / "audit.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, sort_keys=True) + "\n")
    except Exception:  # auditing must never break a session
        pass


# ------------------------------------------------------------------ I/O
def utf8_stdio() -> None:
    """Windows consoles/pipes default to a legacy code page; hook JSON and our output are UTF-8."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


@contextlib.contextmanager
def file_lock(path: Path):
    """Exclusive advisory lock that works on POSIX (fcntl) and Windows (msvcrt)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a+b") as fh:
        if os.name == "nt":
            import msvcrt
            fh.seek(0)
            while True:
                try:
                    msvcrt.locking(fh.fileno(), msvcrt.LK_LOCK, 1)
                    break
                except OSError:
                    time.sleep(0.05)
        else:
            import fcntl
            fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == "nt":
                import msvcrt
                fh.seek(0)
                try:
                    msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
                except OSError:
                    pass


def read_input() -> tuple[dict, bool]:
    """Parse hook JSON from stdin. Returns (data, ok)."""
    utf8_stdio()
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
        return (data if isinstance(data, dict) else {}), True
    except Exception:
        return {}, False


def emit(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj))
    sys.stdout.write("\n")


def pretool_decision(decision: str, reason: str) -> None:
    emit({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                 "permissionDecision": decision,
                                 "permissionDecisionReason": reason}})


def reentry_guard() -> bool:
    """True when we are already inside a framework hook (avoid recursion)."""
    if os.environ.get("SDLC_HOOK_ACTIVE") == "1":
        return True
    os.environ["SDLC_HOOK_ACTIVE"] = "1"
    return False


# ------------------------------------------------------------ path helpers
def rel_path(root: Path, file_path: str) -> str:
    try:
        fp = Path(file_path)
        if not fp.is_absolute():
            fp = root / fp
        return str(fp.resolve().relative_to(root.resolve())).replace("\\", "/")
    except (ValueError, OSError):
        return str(file_path).replace("\\", "/")


def glob_match(path: str, patterns: list[str]) -> str | None:
    """Return the first pattern matching the relative path or any trailing segment/basename."""
    base = os.path.basename(path)
    for pat in patterns:
        if fnmatch.fnmatch(path, pat) or fnmatch.fnmatch(base, pat) or fnmatch.fnmatch("/" + path, pat):
            return pat
    return None


def is_protected(path: str, kind: str) -> str | None:
    cfg = load_config("security/protected-paths.json")
    exceptions = cfg.get("allow_exceptions", [])
    if kind in ("deny_read", "deny_write") and glob_match(path, exceptions):
        return None
    return glob_match(path, cfg.get(kind, []))


# ------------------------------------------------------------- SDLC state
def load_tasks(root: Path) -> list[dict]:
    tdir = sdlc_dir(root) / "tasks"
    tasks = []
    if tdir.is_dir():
        for f in sorted(tdir.glob("T-*.json")):
            t = load_json(f)
            if isinstance(t, dict):
                tasks.append(t)
    return tasks


def load_gates(root: Path) -> dict:
    return load_json(sdlc_dir(root) / "gates" / "gates.json", {}) or {}


def sdlc_active(root: Path) -> bool:
    return (sdlc_dir(root) / "state" / "project.json").is_file()


# --------------------------------------------------------------- evidence
def confined_file(root: Path, rel: str) -> Path | None:
    """Resolve rel under root; return it only if it is a regular file inside the project (no .., absolute escapes, dirs)."""
    try:
        p = (root / rel).resolve() if not os.path.isabs(rel) else Path(rel).resolve()
        p.relative_to(root.resolve())
    except (ValueError, OSError):
        return None
    return p if p.is_file() else None


def _resolve_python(argv):
    """Map a leading `python`/`python3`/`py` to the running interpreter (sys.executable).
    On Windows `python3` is often the Microsoft Store stub that only prints "Python was not found"."""
    import shlex
    aliases = ("python", "python3", "py")
    if isinstance(argv, str):
        m = re.match(r"\s*(python3?|py)(?=\s|$)", argv)
        if not m:
            return argv
        exe = f'"{sys.executable}"' if os.name == "nt" else shlex.quote(sys.executable)
        return exe + argv[m.end():]
    if argv and argv[0] in aliases:
        return [sys.executable, *argv[1:]]
    return argv


def run_evidence(root: Path, name: str, argv: list[str] | str, timeout: int = 300, shell: bool = False, allowlisted: bool = False) -> tuple[Path, dict]:
    """Run a command for real and store {command, exit_code, duration, output_tail} under .sdlc/evidence/.
    The stored file is what quality gates of kind 'command' check. Output is redacted."""
    import subprocess
    started = time.time()
    try:
        r = subprocess.run(_resolve_python(argv), cwd=str(root), capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout, shell=shell)
        code, out = r.returncode, (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired as exc:
        code, out = 124, f"TIMEOUT after {timeout}s\n" + str(exc.stdout or "")[-2000:]
    except OSError as exc:
        code, out = 127, f"could not execute: {exc}"
    safe = re.sub(r"[^A-Za-z0-9_.-]", "-", name)[:60]
    rec = {"name": name, "command": argv if isinstance(argv, str) else " ".join(argv), "exit_code": code, "allowlisted": allowlisted,
           "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started)),
           "duration_s": round(time.time() - started, 2), "output_tail": redact(out[-4000:])}
    path = sdlc_dir(root) / "evidence" / f"{time.strftime('%Y%m%dT%H%M%S', time.gmtime(started))}-{safe}.json"
    write_json(path, rec)
    return path, rec


def configured_command(root: Path, key: str) -> str | None:
    cmds = (load_json(sdlc_dir(root) / "state" / "project.json", {}) or {}).get("commands", {})
    return cmds.get(key)
