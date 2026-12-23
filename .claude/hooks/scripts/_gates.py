"""Quality-gate evaluation shared by scripts/sdlc and hooks. Deterministic; evidence-based."""
from __future__ import annotations

import time
from pathlib import Path

import _lib as L


def gate_config(root: Path) -> dict:
    return (L.load_json(L.sdlc_dir(root) / "gates" / "config.json")
            or L.load_json(L.FRAMEWORK_ROOT / "config" / "quality-gates" / "default.json", {}) or {})


def records(root: Path) -> dict:
    return (L.load_gates(root).get("gates") or {})


def _criterion_status(root: Path, crit: dict, rec: dict | None, cfg: dict) -> tuple[str, str]:
    """Return (status, reason) with status in PASS|FAIL|MISSING|WAIVED."""
    if not rec:
        return "MISSING", "no evidence recorded"
    if rec.get("status") == "waived":
        if crit.get("waivable") and rec.get("waived_by"):
            return "WAIVED", f"waived by {rec['waived_by']}"
        return "FAIL", "invalid waiver"
    if rec.get("status") != "pass":
        return "FAIL", rec.get("note") or "recorded as failed"
    kind = crit.get("kind", "file")
    if kind == "human":
        return ("PASS", "") if rec.get("approved_by") else ("FAIL", "no human approval")
    ev = rec.get("evidence")
    if not ev:
        return "FAIL", "pass without evidence"
    evp = L.confined_file(root, ev)
    if evp is None:
        return "FAIL", f"evidence must be an existing regular file inside the project: {ev}"
    if kind == "command":
        data = L.load_json(evp)
        if evp.parent != (L.sdlc_dir(root) / "evidence").resolve():
            return "FAIL", "command evidence must be produced by `sdlc evidence record` (.sdlc/evidence/)"
        if not isinstance(data, dict) or data.get("exit_code") != 0:
            return "FAIL", "command evidence missing or exit_code != 0"
        if data.get("allowlisted") is not True:
            return "FAIL", "command was not an allow-listed runner (see _policy.ALLOWED_RUNNER)"
    if kind == "value":
        thr = cfg.get("thresholds", {}).get(crit.get("threshold"))
        val = rec.get("value")
        if thr is None or val is None or float(val) < float(thr):
            return "FAIL", f"value {val} below threshold {thr}"
    return "PASS", ""


def evaluate(root: Path) -> dict:
    cfg = gate_config(root)
    recs = records(root)
    out = []
    all_pass = True
    for gate in cfg.get("gates", []):
        grec = (recs.get(gate["id"]) or {}).get("criteria", {})
        crits, ok = [], True
        for crit in gate["criteria"]:
            st, why = _criterion_status(root, crit, grec.get(crit["id"]), cfg)
            crits.append({"id": crit["id"], "status": st, "reason": why})
            ok = ok and st in ("PASS", "WAIVED")
        status = "PASS" if ok else ("FAIL" if any(c["status"] == "FAIL" for c in crits) else "NOT_EVALUATED")
        out.append({"id": gate["id"], "name": gate["name"], "mandatory": gate.get("mandatory", True),
                    "status": status, "criteria": crits})
        if gate.get("mandatory", True) and status != "PASS":
            all_pass = False
    return {"gates": out, "production_ready": all_pass and bool(out)}


def record(root: Path, gate_id: str, crit_id: str, status: str, evidence: str | None = None,
           value: float | None = None, note: str | None = None, **extra) -> dict:
    cfg = gate_config(root)
    gate = next((g for g in cfg.get("gates", []) if g["id"] == gate_id), None)
    if not gate:
        raise ValueError(f"unknown gate {gate_id}")
    crit = next((c for c in gate["criteria"] if c["id"] == crit_id), None)
    if not crit:
        raise ValueError(f"unknown criterion {crit_id} in {gate_id}")
    path = L.sdlc_dir(root) / "gates" / "gates.json"
    data = L.load_json(path, {}) or {}
    g = data.setdefault("gates", {}).setdefault(gate_id, {}).setdefault("criteria", {})
    entry = {"status": status, "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for k, v in (("evidence", evidence), ("value", value), ("note", note)):
        if v is not None:
            entry[k] = v
    entry.update({k: v for k, v in extra.items() if v is not None})
    g[crit_id] = entry
    L.write_json(path, data)
    return entry
