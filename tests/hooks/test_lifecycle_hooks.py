import json, unittest
from _helpers import TmpProject, run_hook, sdlc, FAKE_AWS


class SessionHooks(TmpProject):
    def test_session_start_silent_without_sdlc_state(self):
        code, out, err, _ = run_hook("session_start.py", {"source": "startup", "session_id": "s1"}, self.proj)
        self.assertEqual((code, out.strip()), (0, ""))
        self.assertIn("session_start", self.audit_text())

    def test_session_start_restores_context(self):
        self.init_sdlc()
        sdlc(self.proj, "task", "create", "--title", "Do X", "--agent", "business-analyst")
        code, out, err, _ = run_hook("session_start.py", {"source": "compact", "session_id": "s1"}, self.proj)
        self.assertEqual(code, 0, err)
        for needle in ("SDLC context restored", "T-001", "NOT_STARTED", "G1=", "production_ready=False"):
            self.assertIn(needle, out)

    def test_user_prompt_with_secret_is_blocked_and_not_logged(self):
        code, out, err, js = run_hook("user_prompt_submit.py", {"prompt": f"use key {FAKE_AWS} please"}, self.proj)
        self.assertEqual(js["decision"], "block")
        self.assertNotIn(FAKE_AWS, self.audit_text())

    def test_clean_prompt_passes(self):
        code, out, err, js = run_hook("user_prompt_submit.py", {"prompt": "build an order service"}, self.proj)
        self.assertEqual((code, out.strip()), (0, ""))

    def test_compact_hooks(self):
        self.init_sdlc()
        sdlc(self.proj, "task", "create", "--title", "Do X", "--agent", "qa-agent")
        code, out, err, _ = run_hook("pre_compact.py", {"trigger": "auto"}, self.proj)
        self.assertEqual(code, 0)
        self.assertIn("T-001", out)
        code, out, err, _ = run_hook("post_compact.py", {"trigger": "auto", "compact_summary": "secret summary text"}, self.proj)
        self.assertEqual(code, 0)
        self.assertNotIn("secret summary text", self.audit_text())
        self.assertIn("post_compact", self.audit_text())

    def test_session_end_audited(self):
        self.init_sdlc()
        run_hook("session_end.py", {"session_id": "s9", "reason": "other"}, self.proj)
        self.assertIn("session_end", self.audit_text())
        self.assertTrue((self.proj / ".sdlc/state/last-session.json").exists())


class SubagentHooks(TmpProject):
    def test_start_injects_protocol_and_logs(self):
        code, out, err, js = run_hook("subagent_start.py", {"agent_id": "a1", "agent_type": "qa-agent"}, self.proj)
        self.assertIn("contract block", js["hookSpecificOutput"]["additionalContext"])
        self.assertIn("subagent_start", self.audit_text())

    def stop(self, msg, agent="qa-agent", active=False):
        return run_hook("subagent_stop.py", {"agent_id": "a1", "agent_type": agent, "stop_hook_active": active,
                                             "last_assistant_message": msg}, self.proj)

    def test_specialist_without_contract_block_is_sent_back_once(self):
        _, _, _, js = self.stop("All done!")
        self.assertEqual(js["decision"], "block")
        _, out, _, js = self.stop("All done!", active=True)
        self.assertEqual(out.strip(), "", "must not loop")

    def test_valid_contract_block_passes_and_is_logged(self):
        msg = "Report written.\nTASK_ID: T-004\nSTATUS: COMPLETED\nDELIVERABLES: docs/qa/qa-report.md\nEVIDENCE: none\n"
        _, out, _, _ = self.stop(msg)
        self.assertEqual(out.strip(), "")
        log = self.audit_text()
        self.assertIn('"status": "COMPLETED"', log)
        self.assertIn("T-004", log)

    def test_builtin_agents_not_forced(self):
        _, out, _, _ = self.stop("found it", agent="Explore")
        self.assertEqual(out.strip(), "")


class PermissionRequestHook(TmpProject):
    def test_denies_policy_violations_but_never_allows(self):
        _, _, _, js = run_hook("permission_request.py", {"tool_name": "Bash", "tool_input": {"command": "git push --force"}}, self.proj)
        self.assertEqual(js["hookSpecificOutput"]["decision"]["behavior"], "deny")
        _, out, _, _ = run_hook("permission_request.py", {"tool_name": "Bash", "tool_input": {"command": "mvn test"}}, self.proj)
        self.assertEqual(out.strip(), "")
        _, out, _, _ = run_hook("permission_request.py", {"tool_name": "Bash", "tool_input": {"command": "git push origin feature/x"}}, self.proj)
        self.assertEqual(out.strip(), "", "ask-level commands are left to the human dialog")


if __name__ == "__main__":
    unittest.main()
