import unittest
from _helpers import ROOT, frontmatter, needs_yaml

AGENTS = ["software-engineering-orchestrator", "business-analyst", "solution-architect", "database-architect", "api-architect",
          "software-developer", "testing-agent", "code-review-agent", "security-engineer", "performance-engineer",
          "devops-engineer", "documentation-agent", "qa-agent"]
ALLOWED_KEYS = {"name", "description", "tools", "disallowedTools", "model", "permissionMode", "mcpServers", "hooks", "maxTurns",
                "autoCompactWindow", "skills", "initialPrompt", "memory", "effort", "background", "omitClaudeMd", "isolation"}
MODELS = {"sonnet", "opus", "haiku", "fable", "inherit"}
SPECIALISTS = AGENTS[1:]


@needs_yaml
class AgentTests(unittest.TestCase):
    def fm(self, name):
        return frontmatter(ROOT / ".claude" / "agents" / f"{name}.md")

    def test_all_mandatory_agents_exist(self):
        for a in AGENTS:
            self.assertTrue((ROOT / ".claude" / "agents" / f"{a}.md").is_file(), a)
        files = {p.stem for p in (ROOT / ".claude" / "agents").glob("*.md")}
        self.assertEqual(files, set(AGENTS), "unexpected extra/missing agent files")

    def test_frontmatter_valid(self):
        for a in AGENTS:
            fm, body = self.fm(a)
            self.assertEqual(fm["name"], a)
            self.assertTrue(len(fm["description"]) > 40, a)
            self.assertTrue(set(fm) <= ALLOWED_KEYS, f"{a}: unknown keys {set(fm) - ALLOWED_KEYS}")
            self.assertIn(fm.get("model", "inherit"), MODELS, a)
            self.assertGreater(len(body.split()), 120, f"{a}: instructions too thin")

    def test_specialists_cannot_spawn_agents(self):
        for a in SPECIALISTS:
            fm, _ = self.fm(a)
            tools = [t.strip() for t in fm["tools"].split(",")]
            self.assertFalse(any(t.startswith("Agent") or t == "Task" for t in tools), f"{a} must not delegate")

    def test_orchestrator_allowlists_exactly_the_specialists(self):
        fm, _ = self.fm("software-engineering-orchestrator")
        import re
        m = re.search(r"Agent\(([^)]*)\)", fm["tools"])
        self.assertIsNotNone(m)
        self.assertEqual({x.strip() for x in m.group(1).split(",")}, set(SPECIALISTS))

    def test_orchestrator_cannot_edit_outside_reports(self):
        fm, _ = self.fm("software-engineering-orchestrator")
        args = fm["hooks"]["PreToolUse"][0]["hooks"][0]["args"]
        self.assertIn("docs/reports/", args)
        self.assertNotIn("src/", " ".join(args))

    def test_reviewer_roles_are_read_mostly(self):
        for a in ("code-review-agent", "security-engineer", "performance-engineer", "qa-agent"):
            fm, _ = self.fm(a)
            self.assertNotIn("Edit", fm["tools"], f"{a} must not have Edit")
            args = fm["hooks"]["PreToolUse"][0]["hooks"][0]["args"][1:]
            self.assertTrue(all(x.startswith("docs/") for x in args), f"{a} write scope: {args}")

    def test_only_developer_has_unscoped_write(self):
        for a in SPECIALISTS:
            fm, _ = self.fm(a)
            if a == "software-developer":
                self.assertNotIn("hooks", fm)
            else:
                if "Write" in fm["tools"] or "Edit" in fm["tools"]:
                    self.assertIn("hooks", fm, f"{a} has write tools without path scope")

    def test_preloaded_skills_exist_and_are_model_invocable(self):
        for a in AGENTS:
            fm, _ = self.fm(a)
            for s in fm.get("skills", []):
                sf = ROOT / ".claude" / "skills" / s / "SKILL.md"
                self.assertTrue(sf.is_file(), f"{a}: skill {s} missing")
                sfm, _ = frontmatter(sf)
                self.assertFalse(sfm.get("disable-model-invocation"), f"{a} preloads user-only skill {s}")

    def test_code_review_independence_statements(self):
        _, body = self.fm("code-review-agent")
        self.assertIn("you never edit code", body.lower())
        self.assertIn("CRITICAL", body)
        for field in ("Evidence", "Recommended remediation", "Technical impact"):
            self.assertIn(field, body)

    def test_protocol_block_in_every_specialist(self):
        for a in SPECIALISTS:
            _, body = self.fm(a)
            for token in ("TASK_ID", "STATUS", "DELIVERABLES", "NOT EXECUTED"):
                self.assertIn(token, body, f"{a} lacks {token}")

    def test_statuses_defined(self):
        text = (ROOT / ".claude" / "rules" / "agent-protocol.md").read_text(encoding="utf-8")
        for s in ("NOT_STARTED", "IN_PROGRESS", "BLOCKED", "COMPLETED", "FAILED", "REQUIRES_APPROVAL"):
            self.assertIn(s, text)
        for f in ("TASK_ID", "PROJECT_ID", "OBJECTIVE", "INPUT_CONTEXT", "EXPECTED_DELIVERABLES", "DEPENDENCIES",
                  "CONSTRAINTS", "ACCEPTANCE_CRITERIA", "REQUIRED_TOOLS"):
            self.assertIn(f, text)


if __name__ == "__main__":
    unittest.main()
