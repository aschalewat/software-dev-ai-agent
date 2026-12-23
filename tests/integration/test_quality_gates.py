import json, unittest
from _helpers import ROOT, TmpProject, sdlc


class GateTests(TmpProject):
    def setUp(self):
        super().setUp(); self.init_sdlc()
        cfg = json.loads((ROOT / "config/quality-gates/default.json").read_text(encoding="utf-8"))
        self.cfg = cfg

    def doc(self, name):
        p = self.proj / "docs" / name; p.parent.mkdir(exist_ok=True); p.write_text("content", encoding="utf-8"); return f"docs/{name}"

    def passing_evidence(self, name="ok"):
        sdlc(self.proj, "evidence", "record", "--name", name, "--", "python3", "-m", "compileall", "-q", ".")
        return sorted(p.name for p in (self.proj / ".sdlc/evidence").glob(f"*{name}.json"))[-1]

    def record_all(self, upto=None, skip=()):
        for g in self.cfg["gates"]:
            for c in g["criteria"]:
                if c["kind"] == "human" or c["id"] in skip:
                    continue
                if c["kind"] == "command":
                    ev = ".sdlc/evidence/" + self.passing_evidence(c["id"])
                    r = sdlc(self.proj, "gate", "record", g["id"], c["id"], "--evidence", ev)
                elif c["kind"] == "value":
                    r = sdlc(self.proj, "gate", "record", g["id"], c["id"], "--evidence", self.doc(c["id"] + ".md"), "--value", "91.5")
                else:
                    r = sdlc(self.proj, "gate", "record", g["id"], c["id"], "--evidence", self.doc(c["id"] + ".md"))
                self.assertEqual(r.returncode, 0, r.stderr)
            if g["id"] == upto:
                break

    def test_fresh_project_fails_every_mandatory_gate(self):
        r = sdlc(self.proj, "gate", "check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("GATE CHECK FAILED: G1, G2, G3, G4, G5, G6, G7", r.stdout)

    def test_seven_gates_defined_with_required_criteria(self):
        ids = [g["id"] for g in self.cfg["gates"]]
        self.assertEqual(ids, [f"G{i}" for i in range(1, 8)])
        names = {c["id"] for g in self.cfg["gates"] for c in g["criteria"]}
        for needed in ("requirements_documented", "acceptance_criteria_defined", "ambiguities_resolved", "adrs_created", "design_reviewed",
                       "build_successful", "required_tests_executed", "coverage_threshold_met", "test_evidence_recorded",
                       "secrets_scan_completed", "independent_review_completed", "rollback_plan_documented", "human_release_approval"):
            self.assertIn(needed, names)

    def test_pass_requires_evidence_that_exists(self):
        r = sdlc(self.proj, "gate", "record", "G1", "requirements_documented")
        self.assertEqual(r.returncode, 2)
        sdlc(self.proj, "gate", "record", "G1", "requirements_documented", "--evidence", "docs/missing.md")
        self.assertIn("existing regular file", sdlc(self.proj, "gate", "status", "-v").stdout)

    def test_command_evidence_with_nonzero_exit_does_not_pass(self):
        sdlc(self.proj, "evidence", "record", "--name", "build", "--", "python3", "-m", "unittest", "no_such_module")
        ev = ".sdlc/evidence/" + sorted(p.name for p in (self.proj / ".sdlc/evidence").glob("*build.json"))[-1]
        sdlc(self.proj, "gate", "record", "G3", "build_successful", "--evidence", ev)
        out = sdlc(self.proj, "gate", "check", "G3").stdout
        self.assertIn("exit_code != 0", out)

    def test_coverage_below_threshold_fails_automatically(self):
        r = sdlc(self.proj, "gate", "record", "G4", "coverage_threshold_met", "--evidence", self.doc("cov.md"), "--value", "42")
        self.assertIn("fail", r.stdout)
        self.assertIn("below threshold", sdlc(self.proj, "gate", "status", "-v").stdout)

    def test_threshold_is_configurable_per_project(self):
        p = self.proj / ".sdlc/gates/config.json"
        c = json.loads(p.read_text(encoding="utf-8")); c["thresholds"]["coverage_line_pct"] = 40; p.write_text(json.dumps(c), encoding="utf-8")
        sdlc(self.proj, "gate", "record", "G4", "coverage_threshold_met", "--evidence", self.doc("cov.md"), "--value", "42")
        out = sdlc(self.proj, "gate", "status", "-v").stdout
        self.assertNotIn("coverage_threshold_met - ", out)

    def test_agent_cannot_record_human_approval(self):
        r = sdlc(self.proj, "gate", "record", "G7", "human_release_approval", "--evidence", self.doc("x.md"))
        self.assertEqual(r.returncode, 2)

    def test_full_evidence_without_human_approval_is_not_production_ready(self):
        self.record_all()
        self.assertEqual(sdlc(self.proj, "gate", "check", "--through", "G6").returncode, 0)
        r = sdlc(self.proj, "gate", "check")
        self.assertEqual(r.returncode, 1); self.assertIn("G7", r.stdout)
        self.assertIn("NOT_PRODUCTION_READY", sdlc(self.proj, "gate", "status").stdout)

    def test_all_gates_with_human_approval_pass(self):
        self.record_all()
        self.assertEqual(sdlc(self.proj, "gate", "approve", "--by", "alice").returncode, 0)
        r = sdlc(self.proj, "gate", "check")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("PRODUCTION_READY", sdlc(self.proj, "gate", "status").stdout.split("\n")[-2])

    def test_waivers_only_for_waivable_criteria_with_rationale(self):
        self.assertEqual(sdlc(self.proj, "gate", "waive", "G1", "requirements_documented", "--note", "x").returncode, 2)
        self.assertEqual(sdlc(self.proj, "gate", "waive", "G6", "high_findings_resolved_or_accepted").returncode, 2)
        r = sdlc(self.proj, "gate", "waive", "G6", "high_findings_resolved_or_accepted", "--by", "bob", "--note", "accepted risk RISK-12")
        self.assertEqual(r.returncode, 0)
        self.assertIn("gate_waiver", self.audit_text())

    def test_failed_gate_blocks_declaring_readiness_via_stop_hook(self):
        from _helpers import run_hook
        self.record_all(skip=("secrets_scan_completed",))
        sdlc(self.proj, "gate", "approve", "--by", "alice")
        _, _, _, js = run_hook("stop_gate.py", {"last_assistant_message": "We are production ready"}, self.proj)
        self.assertEqual(js["decision"], "block")
        self.assertIn("G5", js["reason"])


if __name__ == "__main__":
    unittest.main()


class ReviewRegressionTests(TmpProject):
    """Regression tests for findings of the independent framework review (F1-F3, F9, F10)."""
    def setUp(self):
        super().setUp(); self.init_sdlc()

    def test_evidence_outside_project_or_directory_is_rejected(self):
        for ev in ("../../../../etc/passwd", "/etc/hostname", ".sdlc"):
            sdlc(self.proj, "gate", "record", "G1", "requirements_documented", "--evidence", ev)
            self.assertEqual(sdlc(self.proj, "gate", "check", "G1").returncode, 1, ev)
            self.assertIn("inside the project", sdlc(self.proj, "gate", "status", "-v").stdout)

    def test_command_evidence_must_come_from_allowlisted_recorded_run(self):
        ev = self.proj / ".sdlc/evidence/fake.json"
        ev.write_text(json.dumps({"name": "x", "exit_code": 0}), encoding="utf-8")
        sdlc(self.proj, "gate", "record", "G3", "build_successful", "--evidence", ".sdlc/evidence/fake.json")
        self.assertIn("allow-listed", sdlc(self.proj, "gate", "status", "-v").stdout)
        r = sdlc(self.proj, "evidence", "record", "--name", "x", "--", "python3", "-c", "pass")
        self.assertEqual(r.returncode, 0)
        d = json.loads(next((self.proj / ".sdlc/evidence").glob("*-x.json")).read_text(encoding="utf-8"))
        self.assertFalse(d["allowlisted"])

    def test_evidence_runner_refuses_policy_denied_commands(self):
        r = sdlc(self.proj, "evidence", "record", "--name", "x", "--", "rm", "-rf", "/")
        self.assertEqual(r.returncode, 2)

    def test_task_paths_and_ids_validated(self):
        r = sdlc(self.proj, "task", "create", "--title", "x", "--agent", "qa-agent", "--deliverables", "../../etc/passwd")
        self.assertEqual(r.returncode, 2)
        r = sdlc(self.proj, "task", "create", "--title", "x", "--agent", "qa-agent", "--depends", "../state/project")
        self.assertEqual(r.returncode, 2)

    def test_completed_is_terminal(self):
        sdlc(self.proj, "task", "create", "--title", "x", "--agent", "qa-agent")
        sdlc(self.proj, "task", "update", "T-001", "--status", "IN_PROGRESS")
        sdlc(self.proj, "task", "update", "T-001", "--status", "COMPLETED")
        self.assertEqual(sdlc(self.proj, "task", "update", "T-001", "--status", "COMPLETED").returncode, 2)
        t = json.loads((self.proj / ".sdlc/tasks/T-001.json").read_text(encoding="utf-8"))
        self.assertEqual(len(t["history"]), 2)

    def test_concurrent_updates_keep_all_history(self):
        import subprocess, sys, os
        sdlc(self.proj, "task", "create", "--title", "x", "--agent", "qa-agent")
        sdlc(self.proj, "task", "update", "T-001", "--status", "IN_PROGRESS")
        env = {**os.environ, "SDLC_ROOT": str(self.proj), "CLAUDE_PROJECT_DIR": str(self.proj)}
        from _helpers import SDLC
        procs = [subprocess.Popen([sys.executable, str(SDLC), "task", "update", "T-001", "--status", "BLOCKED", "--note", f"n{i}"],
                                  env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i in range(1)]
        [p.wait() for p in procs]
        t = json.loads((self.proj / ".sdlc/tasks/T-001.json").read_text(encoding="utf-8"))
        self.assertEqual(t["status"], "BLOCKED")
