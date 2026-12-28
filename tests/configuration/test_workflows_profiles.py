import json, re, unittest
from _helpers import ROOT, needs_yaml, yaml, frontmatter

AGENTS = {p.stem for p in (ROOT / ".claude/agents").glob("*.md")}
SKILLS = {p.name for p in (ROOT / ".claude/skills").iterdir() if p.is_dir()}
GATES = {g["id"] for g in json.loads((ROOT / "config/quality-gates/default.json").read_text(encoding="utf-8"))["gates"]}
WORKFLOWS = ["complete-sdlc", "feature-development", "bug-fixing", "code-review", "release-management"]


class WorkflowTests(unittest.TestCase):
    def test_workflows_exist(self):
        for w in WORKFLOWS:
            self.assertTrue((ROOT / f"workflows/{w}.md").is_file(), w)

    def test_references_resolve(self):
        for w in WORKFLOWS:
            text = (ROOT / f"workflows/{w}.md").read_text(encoding="utf-8")
            for tok in re.findall(r"`([a-z][a-z0-9\-]+)`", text):
                if tok.endswith(("-agent", "-architect", "-engineer", "-analyst", "-developer", "-orchestrator")) or tok in AGENTS:
                    self.assertIn(tok, AGENTS, f"{w}: unknown agent {tok}")
            for g in re.findall(r"\bG\d\b", text):
                self.assertIn(g, GATES, f"{w}: unknown gate {g}")
            for cmd in re.findall(r"`/([a-z\-]+)", text):
                self.assertIn(cmd, SKILLS, f"{w}: unknown command /{cmd}")

    def test_complete_sdlc_covers_all_twelve_phases_and_all_agents(self):
        text = (ROOT / "workflows/complete-sdlc.md").read_text(encoding="utf-8")
        for i in range(1, 13):
            self.assertRegex(text, re.compile(rf"^\| {i}\s+\|", re.M), f"phase {i}")
        for a in AGENTS - {"software-engineering-orchestrator"}:
            self.assertIn(a, text, a)

    def test_skills_named_in_workflows_exist(self):
        for w in WORKFLOWS:
            for tok in re.findall(r"`([a-z]+(?:-[a-z]+)+)`", (ROOT / f"workflows/{w}.md").read_text(encoding="utf-8")):
                if tok in AGENTS:
                    continue
                if (ROOT / f".claude/skills/{tok}").exists() or tok in ("project-discovery",):
                    continue
                self.assertTrue(tok.startswith(("t-", "g", "docs")) or tok in AGENTS | SKILLS, f"{w}: {tok}")


@needs_yaml
class ProfileTests(unittest.TestCase):
    def test_profiles_valid_and_reference_real_rules(self):
        files = list((ROOT / "config/technology-profiles").glob("*.yaml"))
        ids = set()
        for f in files:
            d = yaml.safe_load(f.read_text(encoding="utf-8"))
            self.assertEqual(d["id"], f.stem)
            self.assertIn(d["status"], ("complete", "extension-point"))
            ids.add(d["id"])
            for r in d.get("rules", []):
                self.assertTrue((ROOT / ".claude/rules" / r).is_file(), f"{f.name}: rule {r}")
        for needed in ("java-enterprise", "javascript-typescript", "python", "nodejs", "react", "angular", "microservices", "event-driven", "mulesoft"):
            self.assertIn(needed, ids)

    def test_java_profile_matches_requirements(self):
        d = yaml.safe_load((ROOT / "config/technology-profiles/java-enterprise.yaml").read_text(encoding="utf-8"))
        flat = json.dumps(d)
        for needle in ("Maven", "PostgreSQL", "Flyway", "Hibernate", "OpenAPI", "JUnit 5", "Mockito", "Testcontainers", "Docker", "GitHub Actions", "GitLab CI"):
            self.assertIn(needle, flat)
        self.assertEqual(d["versions"]["java"], "17")

    def test_language_rules_are_path_scoped(self):
        for r in ("java.md", "spring-boot.md", "sql.md", "database.md", "api-design.md", "testing.md", "devops.md"):
            fm, _ = frontmatter(ROOT / ".claude/rules" / r)
            self.assertTrue(fm.get("paths"), f"{r} must be path-scoped so it never loads for unrelated stacks")

    def test_global_rules_are_stack_neutral(self):
        for r in ("architecture.md", "coding-standards.md", "security.md", "logging.md", "exception-handling.md", "git-conventions.md",
                  "code-review.md", "performance.md", "agent-protocol.md"):
            text = (ROOT / ".claude/rules" / r).read_text(encoding="utf-8")
            self.assertFalse(text.startswith("---\npaths"), r)
        self.assertNotRegex((ROOT / ".claude/rules/coding-standards.md").read_text(encoding="utf-8"), r"Spring|JPA|Maven")

    def test_required_rule_topics_present(self):
        for r in ("architecture", "java", "spring-boot", "api-design", "database", "sql", "security", "testing", "logging",
                  "exception-handling", "documentation", "git-conventions", "code-review", "performance", "dependency-management", "devops"):
            self.assertTrue((ROOT / f".claude/rules/{r}.md").is_file(), r)


if __name__ == "__main__":
    unittest.main()
