import json, unittest
from _helpers import ROOT, needs_yaml, yaml

REQUIRED = {"name", "purpose", "transport", "command", "required_tools", "permissions", "authentication", "env", "install",
            "security", "health_check", "verification", "default_enabled"}
CATEGORIES = {"filesystem", "scm+issues+ci", "database", "browser", "documentation-research", "issue-tracking", "ci-cd", "monitoring"}


@needs_yaml
class McpTests(unittest.TestCase):
    def reg(self):
        return yaml.safe_load((ROOT / "mcp/registry.yaml").read_text(encoding="utf-8"))

    def test_registry_entries_complete(self):
        servers = self.reg()["servers"]
        self.assertGreaterEqual(len(servers), 10)
        names = [s["name"] for s in servers]
        self.assertEqual(len(names), len(set(names)))
        for s in servers:
            self.assertTrue(REQUIRED <= set(s), f"{s['name']}: missing {REQUIRED - set(s)}")

    def test_all_servers_optional_and_disabled_by_default(self):
        for s in self.reg()["servers"]:
            self.assertFalse(s["default_enabled"], s["name"])

    def test_every_category_from_requirements_is_covered(self):
        cats = {s["category"] for s in self.reg()["servers"]}
        for needed in ("filesystem", "database", "browser", "documentation-research", "issue-tracking", "ci-cd", "monitoring"):
            self.assertIn(needed, cats)
        self.assertTrue(any("scm" in c for c in cats))

    def test_templates_exist_and_are_valid_mcp_json(self):
        for s in self.reg()["servers"]:
            if s.get("template"):
                d = json.loads((ROOT / s["template"]).read_text(encoding="utf-8"))
                self.assertIn("mcpServers", d)
                for cfg in d["mcpServers"].values():
                    self.assertTrue("command" in cfg or "url" in cfg)

    def test_credentials_only_via_env_expansion(self):
        import re
        for f in (ROOT / "mcp/examples").glob("*.json"):
            for m in re.finditer(r'"(Authorization|[A-Z_]*(TOKEN|KEY|URI|PASSWORD)[A-Z_]*)":\s*"([^"]*)"', f.read_text(encoding="utf-8")):
                self.assertIn("${", m.group(3), f"{f.name}: {m.group(1)} must use ${{VAR}}")

    def test_database_defaults_to_read_only(self):
        pg = json.loads((ROOT / "mcp/examples/postgres.json").read_text(encoding="utf-8"))["mcpServers"]["postgres"]
        self.assertIn("--access-mode=restricted", pg["args"])
        entry = next(s for s in self.reg()["servers"] if s["name"] == "postgres")
        self.assertIn("read-only", entry["permissions"].lower())
        self.assertIn("archived", entry["security"].lower())

    def test_env_vars_documented_in_env_example(self):
        env = (ROOT / ".env.example").read_text(encoding="utf-8")
        for s in self.reg()["servers"]:
            for v in s["env"]:
                if v in ("DATABASE_URI",):
                    continue
                if v.startswith(("GITHUB", "GITLAB")):
                    self.assertIn(v, env, v)

    def test_unverified_entries_are_labelled(self):
        for s in self.reg()["servers"]:
            self.assertIn(s["verification"], ("vendor-readme", "unverified", "in-repo-tested"))


class McpClaudeCodeIntegration(unittest.TestCase):
    @unittest.skip("NOT EXECUTED: needs an authenticated Claude Code session and installed MCP servers (see docs/mcp/mcp-guide.md)")
    def test_servers_connect(self):
        pass


if __name__ == "__main__":
    unittest.main()
