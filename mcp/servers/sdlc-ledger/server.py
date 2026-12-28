#!/usr/bin/env python3
"""sdlc-ledger: a minimal, read-only MCP server (stdio) over the SDLC task ledger and quality gates.

It exposes `scripts/sdlc` read operations as MCP tools so any MCP client can see engagement progress without
shell access. It is read-only by design: no tool creates tasks, records evidence, approves or waives gates
(release approval stays a human decision made on the command line).

Standard library only. Transport: newline-delimited JSON-RPC 2.0 on stdin/stdout (MCP stdio transport).
Project root: $SDLC_ROOT, else $CLAUDE_PROJECT_DIR, else the current directory.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

SERVER_INFO = {"name": "sdlc-ledger", "version": "1.0.0"}
DEFAULT_PROTOCOL = "2025-06-18"
SDLC = Path(__file__).resolve().parents[3] / "scripts" / "sdlc"
TASK_ID = re.compile(r"^T-\d{3,6}$")
GATE_ID = re.compile(r"^G[1-9]$")
CONFIG_KEY = re.compile(r"^[A-Za-z0-9_.\-]{1,80}$")
TIMEOUT_S = 60
MAX_OUTPUT = 60_000

_NO_ARGS = {"type": "object", "properties": {}, "additionalProperties": False}
TOOLS = {
    "sdlc_task_list": {
        "description": "List all tasks in the SDLC task ledger with agent, status and dependencies.",
        "inputSchema": _NO_ARGS,
        "argv": lambda a: ["task", "list"],
    },
    "sdlc_task_ready": {
        "description": "List tasks whose dependencies are all COMPLETED (safe to start next).",
        "inputSchema": _NO_ARGS,
        "argv": lambda a: ["task", "ready"],
    },
    "sdlc_task_show": {
        "description": "Show one task brief (objective, deliverables, acceptance criteria, status history).",
        "inputSchema": {"type": "object", "properties": {"task_id": {"type": "string", "pattern": "^T-\\d{3,6}$"}},
                        "required": ["task_id"], "additionalProperties": False},
        "argv": lambda a: ["task", "show", _require(a, "task_id", TASK_ID)],
    },
    "sdlc_gate_status": {
        "description": "Show the status of the quality gates, optionally for one gate (G1..G7).",
        "inputSchema": {"type": "object", "properties": {"gate": {"type": "string", "pattern": "^G[1-9]$"}},
                        "additionalProperties": False},
        "argv": lambda a: ["gate", "status"] + ([_require(a, "gate", GATE_ID)] if a.get("gate") else []),
    },
    "sdlc_config_get": {
        "description": "Read one value from .sdlc/state/project.json (for example profile or commands.test).",
        "inputSchema": {"type": "object", "properties": {"key": {"type": "string", "pattern": "^[A-Za-z0-9_.\\-]{1,80}$"}},
                        "required": ["key"], "additionalProperties": False},
        "argv": lambda a: ["config", "get", _require(a, "key", CONFIG_KEY)],
    },
}


class ToolInputError(ValueError):
    pass


def _require(args: dict, name: str, pattern: re.Pattern) -> str:
    value = args.get(name)
    if not isinstance(value, str) or not pattern.match(value):
        raise ToolInputError(f"invalid or missing argument '{name}'")
    return value


def project_root() -> Path:
    return Path(os.environ.get("SDLC_ROOT") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()).resolve()


def run_tool(name: str, args: dict) -> tuple[str, bool]:
    """Run a read-only sdlc command. Returns (text, is_error). Never raises for tool-level failures."""
    spec = TOOLS[name]
    try:
        argv = spec["argv"](args)
    except ToolInputError as exc:
        return str(exc), True
    root = str(project_root())
    env = {**os.environ, "SDLC_ROOT": root, "CLAUDE_PROJECT_DIR": root}
    try:
        proc = subprocess.run([sys.executable, str(SDLC), *argv], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", env=env, cwd=root, timeout=TIMEOUT_S)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"could not run sdlc: {type(exc).__name__}", True
    text = (proc.stdout or "") + (("\n" + proc.stderr) if proc.returncode and proc.stderr else "")
    if len(text) > MAX_OUTPUT:
        text = text[:MAX_OUTPUT] + "\n[truncated]"
    return text.strip() or "(no output)", proc.returncode != 0


def _result(msg_id, result):
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def _error(msg_id, code, message):
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}


def handle(msg: object) -> dict | None:
    """Handle one JSON-RPC message; returns a response, or None for notifications."""
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or "method" not in msg:
        return _error(msg.get("id") if isinstance(msg, dict) else None, -32600, "invalid request")
    method, msg_id, params = msg["method"], msg.get("id"), msg.get("params") or {}
    if "id" not in msg:
        return None  # notification (e.g. notifications/initialized): no reply
    if not isinstance(params, dict):
        return _error(msg_id, -32602, "params must be an object")
    if method == "initialize":
        return _result(msg_id, {"protocolVersion": params.get("protocolVersion") or DEFAULT_PROTOCOL,
                                "capabilities": {"tools": {"listChanged": False}}, "serverInfo": SERVER_INFO})
    if method == "ping":
        return _result(msg_id, {})
    if method == "tools/list":
        return _result(msg_id, {"tools": [{"name": n, "description": t["description"], "inputSchema": t["inputSchema"],
                                           "annotations": {"readOnlyHint": True, "destructiveHint": False}}
                                          for n, t in TOOLS.items()]})
    if method == "tools/call":
        name, args = params.get("name"), params.get("arguments") or {}
        if name not in TOOLS:
            return _error(msg_id, -32602, f"unknown tool: {name!r}")
        if not isinstance(args, dict):
            return _error(msg_id, -32602, "arguments must be an object")
        text, is_error = run_tool(name, args)
        return _result(msg_id, {"content": [{"type": "text", "text": text}], "isError": is_error})
    return _error(msg_id, -32601, f"method not found: {method}")


def main() -> int:
    for stream in (sys.stdin, sys.stdout):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            response = handle(json.loads(line))
        except json.JSONDecodeError:
            response = _error(None, -32700, "parse error")
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
