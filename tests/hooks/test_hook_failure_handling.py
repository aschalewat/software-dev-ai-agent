import os, shutil, unittest
from pathlib import Path
from _helpers import ROOT, TmpProject, run_hook, decision


class FailureHandling(TmpProject):
    def test_invalid_json_is_non_blocking_error_not_a_crash(self):
        for script in ("pretool_bash_guard.py", "pretool_file_guard.py", "pretool_path_scope.py", "permission_request.py"):
            code, out, err, _ = run_hook(script, None, self.proj, raw="{not json")
            self.assertEqual(code, 1, script)
            self.assertNotIn("Traceback", err, script)

    def test_lifecycle_hooks_survive_empty_input(self):
        for script in ("session_start.py", "subagent_start.py", "subagent_stop.py", "stop_gate.py", "pre_compact.py",
                       "post_compact.py", "session_end.py", "user_prompt_submit.py"):
            code, out, err, _ = run_hook(script, None, self.proj, raw="")
            self.assertEqual(code, 0, f"{script}: {err}")

    def test_missing_policy_file_fails_safe_to_ask(self):
        fw = self.proj / "fw"
        shutil.copytree(ROOT / ".claude/hooks/scripts", fw / ".claude/hooks/scripts", ignore=shutil.ignore_patterns("__pycache__"))
        (fw / "config/security").mkdir(parents=True)
        code, out, err, js = run_hook("pretool_bash_guard.py", {"tool_name": "Bash", "tool_input": {"command": "ls"}}, self.proj,
                                      hooks_dir=fw / ".claude/hooks/scripts")
        self.assertEqual(code, 0)
        self.assertEqual(decision(js), "ask")
        self.assertIn("policy", js["hookSpecificOutput"]["permissionDecisionReason"].lower())

    def test_audit_failure_never_breaks_hook(self):
        # make .sdlc a file so the audit directory cannot be created
        (self.proj / ".sdlc").write_text("blocker", encoding="utf-8")
        code, out, err, js = run_hook("pretool_bash_guard.py", {"tool_name": "Bash", "tool_input": {"command": "rm -rf /"}}, self.proj)
        self.assertEqual(code, 0)
        self.assertEqual(decision(js), "deny")

    def test_recursion_guard_for_subprocess_hooks(self):
        (self.proj / "a.py").write_text("x=1\n", encoding="utf-8")
        code, out, err, _ = run_hook("posttool_format.py", {"tool_name": "Write", "tool_input": {"file_path": str(self.proj / "a.py")}},
                                     self.proj, env={"SDLC_HOOK_ACTIVE": "1"})
        self.assertEqual((code, out.strip()), (0, ""))

    def test_security_guards_ignore_reentry_flag(self):
        _, _, _, js = run_hook("pretool_bash_guard.py", {"tool_name": "Bash", "tool_input": {"command": "rm -rf /"}}, self.proj,
                               env={"SDLC_HOOK_ACTIVE": "1"})
        self.assertEqual(decision(js), "deny")

    def test_hook_scripts_have_no_network_or_claude_invocation(self):
        for f in (ROOT / ".claude/hooks/scripts").glob("*.py"):
            text = f.read_text(encoding="utf-8")
            for bad in ("import requests", "urllib.request", "socket", '"claude"', "'claude'"):
                self.assertNotIn(bad, text, f"{f.name}: {bad}")


class PostToolHooks(TmpProject):
    def test_secret_scan_warns_and_logs_without_value(self):
        from _helpers import FAKE_AWS
        f = self.proj / "App.java"; f.write_text(f'class A {{ String k = "{FAKE_AWS}"; }}', encoding="utf-8")
        code, out, err, js = run_hook("posttool_secret_scan.py", {"tool_name": "Write", "tool_input": {"file_path": str(f)}}, self.proj)
        self.assertIn("SECURITY WARNING", js["hookSpecificOutput"]["additionalContext"])
        self.assertNotIn(FAKE_AWS, out + self.audit_text())

    def test_changed_files_recorded_when_sdlc_active(self):
        self.init_sdlc()
        f = self.proj / "A.java"; f.write_text("class A {}", encoding="utf-8")
        run_hook("posttool_secret_scan.py", {"tool_name": "Edit", "tool_input": {"file_path": str(f)}}, self.proj)
        self.assertIn("A.java", (self.proj / ".sdlc/state/changed-files.txt").read_text(encoding="utf-8"))

    def test_format_dry_run_only_logs(self):
        f = self.proj / "a.py"; f.write_text("x   =   1\n", encoding="utf-8")
        code, out, err, _ = run_hook("posttool_format.py", {"tool_name": "Write", "tool_input": {"file_path": str(f)}}, self.proj,
                                     env={"SDLC_HOOKS_DRY_RUN": "1"})
        self.assertEqual(code, 0)
        self.assertEqual(f.read_text(encoding="utf-8"), "x   =   1\n")

    def test_format_disabled_does_nothing(self):
        f = self.proj / "a.py"; f.write_text("x   =   1\n", encoding="utf-8")
        run_hook("posttool_format.py", {"tool_name": "Write", "tool_input": {"file_path": str(f)}}, self.proj, env={"SDLC_HOOK_FORMAT": "0"})
        self.assertEqual(f.read_text(encoding="utf-8"), "x   =   1\n")

    @unittest.skipUnless(shutil.which("ruff") or shutil.which("black"), "NOT EXECUTED: no python formatter (ruff/black) installed")
    def test_format_runs_installed_formatter(self):
        f = self.proj / "a.py"; f.write_text("x   =   1\n", encoding="utf-8")
        run_hook("posttool_format.py", {"tool_name": "Write", "tool_input": {"file_path": str(f)}}, self.proj)
        self.assertEqual(f.read_text(encoding="utf-8"), "x = 1\n")


if __name__ == "__main__":
    unittest.main()
