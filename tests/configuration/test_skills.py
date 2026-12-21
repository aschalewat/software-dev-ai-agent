import re, unittest
from _helpers import ROOT, frontmatter, needs_yaml

CORE = ["project-discovery", "requirements-analysis", "create-user-stories", "architecture-design", "database-design", "generate-erd",
        "api-design", "generate-openapi", "implementation-planning", "software-development", "unit-test-generation",
        "integration-test-generation", "api-testing", "code-review", "security-audit", "performance-review", "dependency-audit",
        "bug-investigation", "bug-remediation", "refactoring", "documentation-generation", "docker-build", "cicd-generation",
        "release-readiness", "production-readiness", "project-health-check"]
COMMANDS = ["build-software", "design-software", "analyse-requirements", "design-database", "design-api", "implement-feature",
            "run-tests", "review-code", "security-audit", "fix-defects", "refactor", "generate-documentation", "prepare-release",
            "production-readiness", "project-health"]
USER_ONLY = ["bug-remediation", "refactoring", "docker-build", "cicd-generation", "release-readiness", "production-readiness",
             "build-software", "implement-feature", "fix-defects", "refactor", "prepare-release"]
SECTIONS = ["## Invocation", "## Inputs", "## Preconditions", "## Workflow", "## Expected outputs", "## Validation criteria", "## Error handling"]
SKILL_KEYS = {"name", "description", "when_to_use", "argument-hint", "arguments", "disable-model-invocation", "user-invocable",
              "allowed-tools", "disallowed-tools", "model", "effort", "context", "agent", "hooks", "paths", "shell"}
SKILLS = ROOT / ".claude" / "skills"


@needs_yaml
class SkillTests(unittest.TestCase):
    def test_all_core_skills_and_commands_exist(self):
        for s in set(CORE) | set(COMMANDS):
            self.assertTrue((SKILLS / s / "SKILL.md").is_file(), s)

    def test_frontmatter_and_structure(self):
        for d in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
            fm, body = frontmatter(d / "SKILL.md")
            self.assertEqual(fm["name"], d.name)
            self.assertTrue(30 < len(fm["description"]) <= 1000, d.name)
            self.assertNotIn("<", fm["description"])
            self.assertTrue(set(fm) <= SKILL_KEYS, f"{d.name}: {set(fm) - SKILL_KEYS}")
            for sec in SECTIONS:
                self.assertIn(sec, body, f"{d.name} missing {sec}")
            self.assertGreaterEqual(len(re.findall(r"^\d+\. ", body, re.M)), 2, f"{d.name}: workflow steps")
            self.assertLess(len(body.splitlines()), 120, f"{d.name}: keep skills modular")

    def test_destructive_skills_are_user_invoked_only(self):
        for s in USER_ONLY:
            fm, _ = frontmatter(SKILLS / s / "SKILL.md")
            self.assertTrue(fm.get("disable-model-invocation"), s)

    def test_command_entry_points_are_user_invoked(self):
        for s in set(COMMANDS) - set(CORE):
            fm, _ = frontmatter(SKILLS / s / "SKILL.md")
            self.assertTrue(fm.get("disable-model-invocation"), s)

    def test_read_only_skills_do_not_pre_approve_writes(self):
        for d in SKILLS.iterdir():
            fm, _ = frontmatter(d / "SKILL.md")
            at = str(fm.get("allowed-tools", ""))
            self.assertNotRegex(at, r"\b(Bash|Write|Edit)\b", d.name)

    def test_referenced_files_exist(self):
        for d in SKILLS.iterdir():
            _, body = frontmatter(d / "SKILL.md")
            for tok in re.findall(r"`([^`\s]+)`", body):
                if re.match(r"^references/[\w.\-]+$", tok):
                    self.assertTrue((d / tok).is_file(), f"{d.name}: {tok}")
                m = re.match(r"^((?:scripts|\.claude|config|templates|workflows|mcp)/[\w./\-]+)$", tok)
                if m and "*" not in tok:
                    self.assertTrue((ROOT / m.group(1)).exists(), f"{d.name}: {tok}")

    def test_bundled_scripts_run(self):
        import subprocess, sys
        r = subprocess.run([sys.executable, str(SKILLS / "project-discovery/scripts/discover.py"), "--root", str(ROOT / "templates")],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        import json
        self.assertIn("languages", json.loads(r.stdout))

    def test_example_pipelines_parse(self):
        import yaml
        for f in (SKILLS / "cicd-generation" / "references").glob("*.example"):
            self.assertIsInstance(yaml.safe_load(f.read_text(encoding="utf-8")), dict, f.name)


class SkillsNoYaml(unittest.TestCase):
    def test_skill_dirs_present(self):
        self.assertGreaterEqual(len([p for p in SKILLS.iterdir() if p.is_dir()]), 39)


if __name__ == "__main__":
    unittest.main()
