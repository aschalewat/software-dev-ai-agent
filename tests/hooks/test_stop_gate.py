import json, unittest
from _helpers import TmpProject, run_hook, sdlc


class StopGateTests(TmpProject):
    def stop(self, msg="", env=None, **extra):
        return run_hook("stop_gate.py", {"session_id": "s", "stop_hook_active": False, "last_assistant_message": msg, **extra},
                        self.proj, env=env)

    def test_inactive_without_sdlc_state(self):
        _, out, _, _ = self.stop("The system is production ready")
        self.assertEqual(out.strip(), "")

    def test_blocks_unsupported_production_ready_claim(self):
        self.init_sdlc()
        _, _, _, js = self.stop("Great news: the application is production ready.")
        self.assertEqual(js["decision"], "block")
        self.assertIn("G1", js["reason"])

    def test_negated_or_conditional_statements_pass(self):
        self.init_sdlc()
        for msg in ("The project is not production-ready: gates G1..G7 failed.", "It will be release ready once G7 is approved.",
                    "Verdict: NOT_READY", "Status isn't production ready yet."):
            _, out, _, _ = self.stop(msg)
            self.assertEqual(out.strip(), "", msg)

    def test_stop_hook_active_never_blocks(self):
        self.init_sdlc()
        _, out, _, _ = run_hook("stop_gate.py", {"stop_hook_active": True, "last_assistant_message": "production ready"}, self.proj)
        self.assertEqual(out.strip(), "")

    def test_unfinished_tasks_flagged_unless_background_work_runs(self):
        self.init_sdlc()
        sdlc(self.proj, "task", "create", "--title", "x", "--agent", "software-developer")
        sdlc(self.proj, "task", "update", "T-001", "--status", "IN_PROGRESS")
        _, _, _, js = self.stop("done")
        self.assertIn("T-001", js["reason"])
        _, out, _, _ = self.stop("done", background_tasks=[{"id": "b", "type": "subagent", "status": "running"}])
        self.assertEqual(out.strip(), "")

    def test_dry_run_does_not_block(self):
        self.init_sdlc()
        _, out, _, _ = self.stop("production ready", env={"SDLC_HOOKS_DRY_RUN": "1"})
        self.assertEqual(out.strip(), "")
        self.assertIn("dry_run_would_block", self.audit_text())

    def _project_with_tests(self, passing):
        self.init_sdlc()
        (self.proj / "t").mkdir()
        (self.proj / "t" / "test_x.py").write_text(f"import unittest\nclass T(unittest.TestCase):\n    def test(self):\n        self.assertTrue({passing})\n", encoding="utf-8")
        r = sdlc(self.proj, "config", "set", "commands.test", "python3 -m unittest discover -s t")
        self.assertEqual(r.returncode, 0, r.stderr)
        marker = self.proj / ".sdlc/state/changed-files.txt"
        marker.write_text("src/A.java\n", encoding="utf-8")
        return marker

    def test_runs_real_tests_on_stop_when_enabled(self):
        marker = self._project_with_tests(True)
        _, out, _, _ = self.stop("done", env={"SDLC_HOOK_TEST_ON_STOP": "1"})
        self.assertEqual(out.strip(), "")
        ev = list((self.proj / ".sdlc/evidence").glob("*tests-on-stop.json"))
        self.assertEqual(len(ev), 1)
        self.assertEqual(json.loads(ev[0].read_text(encoding="utf-8"))["exit_code"], 0)
        self.assertEqual(marker.read_text(encoding="utf-8"), "")

    def test_failing_tests_block_stop_with_evidence(self):
        self._project_with_tests(False)
        _, _, _, js = self.stop("done", env={"SDLC_HOOK_TEST_ON_STOP": "1"})
        self.assertEqual(js["decision"], "block")
        self.assertIn("test command failed", js["reason"])

    def test_non_allowlisted_command_is_never_executed(self):
        self.init_sdlc()
        pj = self.proj / ".sdlc/state/project.json"
        d = json.loads(pj.read_text(encoding="utf-8")); d["commands"] = {"test": f"touch {self.proj}/PWNED"}; pj.write_text(json.dumps(d), encoding="utf-8")
        (self.proj / ".sdlc/state/changed-files.txt").write_text("a\n", encoding="utf-8")
        self.stop("done", env={"SDLC_HOOK_TEST_ON_STOP": "1"})
        self.assertFalse((self.proj / "PWNED").exists())
        self.assertIn("test_on_stop_refused", self.audit_text())


if __name__ == "__main__":
    unittest.main()
