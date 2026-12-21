import json, re, unittest
from _helpers import ROOT, frontmatter, needs_yaml

VALID_EVENTS = {"SessionStart", "Setup", "InstructionsLoaded", "UserPromptSubmit", "UserPromptExpansion", "PreSkillShellCommand",
                "PreToolUse", "PermissionRequest", "PermissionDenied", "PostToolUse", "PostToolUseFailure", "PostToolBatch",
                "Notification", "MessageDisplay", "SubagentStart", "SubagentStop", "TaskCreated", "TaskCompleted", "Stop",
                "StopFailure", "Interrupt", "TeammateIdle", "ConfigChange", "CwdChanged", "DirectoryAdded", "FileChanged",
                "WorktreeCreate", "WorktreeRemove", "PreCompact", "PostCompact", "PreModelSwitch", "PostModelSwitch",
                "Elicitation", "ElicitationResult", "SessionEnd"}
REQUIRED_EVENTS = {"SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "PermissionRequest", "SubagentStart",
                   "SubagentStop", "Stop", "PreCompact", "PostCompact", "SessionEnd"}
RULE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\(.+\))?$")


def load():
    return json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))


class SettingsTests(unittest.TestCase):
    def test_settings_json_valid(self):
        self.assertIsInstance(load(), dict)

    def test_example_local_settings_valid_and_has_no_secrets(self):
        d = json.loads((ROOT / ".claude" / "settings.local.json.example").read_text(encoding="utf-8"))
        self.assertIsInstance(d, dict)

    def test_permission_rules_well_formed(self):
        perms = load()["permissions"]
        for kind in ("allow", "ask", "deny"):
            for r in perms.get(kind, []):
                self.assertRegex(r, RULE, f"{kind}: {r}")

    def test_default_mode_is_not_bypass(self):
        p = load()["permissions"]
        self.assertNotIn(p.get("defaultMode"), ("bypassPermissions", "dontAsk"))

    def test_no_blanket_allow_rules(self):
        allow = load()["permissions"]["allow"]
        for bad in ("Bash", "Bash(*)", "Write", "Edit", "WebFetch", "*"):
            self.assertNotIn(bad, allow)

    def test_least_privilege_deny_and_ask_rules(self):
        p = load()["permissions"]
        deny, ask = " ".join(p["deny"]), " ".join(p["ask"])
        for needle in ("Read(./.env)", "git push --force", "git reset --hard", "sudo", "terraform destroy", "kubectl delete"):
            self.assertIn(needle, deny)
        for needle in ("git push", "gate approve", "docker push", "npm publish", "terraform apply"):
            self.assertIn(needle, ask)

    def test_no_allow_rule_overlaps_a_deny_rule_exactly(self):
        p = load()["permissions"]
        self.assertFalse(set(p["allow"]) & set(p["deny"]))

    def test_all_required_hook_events_configured_and_valid(self):
        hooks = load()["hooks"]
        self.assertTrue(REQUIRED_EVENTS <= set(hooks), REQUIRED_EVENTS - set(hooks))
        self.assertTrue(set(hooks) <= VALID_EVENTS, set(hooks) - VALID_EVENTS)

    def test_hook_handlers_have_scripts_timeouts_and_exec_form(self):
        for event, groups in load()["hooks"].items():
            for g in groups:
                for h in g["hooks"]:
                    self.assertEqual(h["type"], "command")
                    self.assertIn("args", h, f"{event}: use exec form with args")
                    self.assertTrue(0 < h["timeout"] <= 600, f"{event} timeout")
                    script = h["args"][0].replace("${CLAUDE_PROJECT_DIR}", str(ROOT))
                    self.assertTrue((ROOT / script).is_file() if not script.startswith("/") else __import__("os").path.isfile(script), script)

    def test_no_secrets_in_settings(self):
        import sys
        sys.path.insert(0, str(ROOT / ".claude" / "hooks" / "scripts"))
        import _lib
        for f in (".claude/settings.json", ".claude/settings.local.json.example", ".env.example"):
            self.assertEqual(_lib.find_secrets((ROOT / f).read_text(encoding="utf-8")), [], f)

    def test_local_settings_and_env_are_gitignored(self):
        gi = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for needle in (".claude/settings.local.json", ".env", "!.env.example"):
            self.assertIn(needle, gi)

    @needs_yaml
    def test_agent_scoped_hooks_reference_existing_scripts(self):
        for f in (ROOT / ".claude" / "agents").glob("*.md"):
            fm, _ = frontmatter(f)
            for event, groups in (fm.get("hooks") or {}).items():
                self.assertIn(event, VALID_EVENTS)
                for g in groups:
                    for h in g["hooks"]:
                        path = h["args"][0].replace("${CLAUDE_PROJECT_DIR}", str(ROOT))
                        self.assertTrue(__import__("os").path.isfile(path), f"{f.name}: {path}")


if __name__ == "__main__":
    unittest.main()
