import unittest
from _helpers import TmpProject, run_hook, run_scoped, decision, FAKE_AWS, FAKE_GH


class FileGuardTests(TmpProject):
    def verdict(self, tool, path, **ti):
        payload = {"tool_name": tool, "tool_input": {"file_path": str(self.proj / path), **ti}}
        code, out, err, js = run_hook("pretool_file_guard.py", payload, self.proj)
        self.assertEqual(code, 0, err)
        return decision(js)

    def test_reading_secrets_is_denied(self):
        for p in (".env", ".env.production", "keys/server.pem", "deploy/id_rsa", "secrets/token.txt", ".claude/settings.local.json"):
            with self.subTest(p=p):
                self.assertEqual(self.verdict("Read", p), "deny")

    def test_template_env_and_normal_files_are_readable(self):
        for p in (".env.example", "src/Main.java", "README.md"):
            self.assertIsNone(self.verdict("Read", p), p)

    def test_writing_protected_paths_is_denied(self):
        for p in (".env", ".git/config", "certs/a.key", ".sdlc/audit/audit.jsonl", ".sdlc/gates/gates.json", ".sdlc/evidence/x.json", ".sdlc/tasks/T-001.json", ".sdlc/state/project.json", "sub/.git/config", "sub/secrets/a"):
            self.assertEqual(self.verdict("Write", p, content="x"), "deny", p)

    def test_secret_content_is_denied_for_write_edit_multiedit(self):
        self.assertEqual(self.verdict("Write", "src/A.java", content=f'String k = "{FAKE_AWS}";'), "deny")
        self.assertEqual(self.verdict("Edit", "src/A.java", old_string="a", new_string=f"token={FAKE_GH}"), "deny")
        self.assertEqual(self.verdict("MultiEdit", "src/A.java", edits=[{"old_string": "a", "new_string": FAKE_AWS}]), "deny")

    def test_placeholders_and_normal_content_pass(self):
        self.assertIsNone(self.verdict("Write", ".env.example", content="GITHUB_PERSONAL_ACCESS_TOKEN=\nPASSWORD=changeme-example"))
        self.assertIsNone(self.verdict("Write", "src/A.java", content='String p = "${DB_PASSWORD}";'))
        self.assertIsNone(self.verdict("Write", "src/A.java", content="class A {}"))

    def test_framework_configuration_requires_human_confirmation(self):
        for p in (".claude/settings.json", ".claude/hooks/scripts/x.py", "config/quality-gates/default.json", ".github/workflows/ci.yml"):
            self.assertEqual(self.verdict("Write", p, content="{}"), "ask", p)

    def test_notebook_path_is_checked(self):
        payload = {"tool_name": "NotebookEdit", "tool_input": {"notebook_path": str(self.proj / ".env"), "new_source": "x"}}
        _, _, _, js = run_hook("pretool_file_guard.py", payload, self.proj)
        self.assertEqual(decision(js), "deny")


class PathScopeTests(TmpProject):
    def check(self, path, scope=("docs/reviews/",)):
        payload = {"tool_name": "Write", "agent_type": "code-review-agent", "tool_input": {"file_path": str(path), "content": "x"}}
        code, out, err, js = run_scoped("pretool_path_scope.py", payload, self.proj, scope)
        self.assertEqual(code, 0, err)
        return decision(js)

    def test_inside_scope_allowed(self):
        self.assertIsNone(self.check(self.proj / "docs/reviews/r.md"))
        self.assertEqual(self.check(self.proj / ".sdlc/evidence/e.json"), "deny", "state only via scripts/sdlc")

    def test_outside_scope_denied(self):
        self.assertEqual(self.check(self.proj / "src/Main.java"), "deny")
        self.assertEqual(self.check(self.proj / "docs/other.md"), "deny")

    def test_path_traversal_and_outside_project_denied(self):
        self.assertEqual(self.check(self.proj / "docs/reviews/../../src/Main.java"), "deny")
        self.assertEqual(self.check("/etc/passwd"), "deny")

    def test_multiple_prefixes(self):
        self.assertIsNone(self.check(self.proj / "Dockerfile", ("Dockerfile", ".github/")))
        self.assertIsNone(self.check(self.proj / ".github/workflows/ci.yml", ("Dockerfile", ".github/")))

    def test_denial_is_audited(self):
        self.check(self.proj / "src/A.java")
        self.assertIn("scope_deny", self.audit_text())


if __name__ == "__main__":
    unittest.main()
