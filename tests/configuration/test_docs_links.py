import re, unittest
from _helpers import ROOT

DOCS = ["README.md", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", "CLAUDE.md"]
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")


def md_files():
    for p in ROOT.rglob("*.md"):
        if any(x in p.parts for x in (".git", ".sdlc", "node_modules", "templates")):
            continue
        yield p


class DocsTests(unittest.TestCase):
    def test_required_documents_exist(self):
        for d in DOCS:
            self.assertTrue((ROOT / d).is_file(), d)

    def test_relative_links_resolve(self):
        missing = []
        for p in md_files():
            text = re.sub(r"```.*?```", "", p.read_text(encoding="utf-8"), flags=re.S)
            for target in LINK.findall(text):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                path = (p.parent / target.split("#")[0]).resolve()
                if not path.exists():
                    missing.append(f"{p.relative_to(ROOT)} -> {target}")
        self.assertEqual(missing, [])

    def test_all_required_doc_topics_exist(self):
        topics = ["architecture/overview.md", "architecture/agent-teams.md", "getting-started/installation.md", "getting-started/first-run.md",
                  "configuration/settings-and-permissions.md", "configuration/rules-guide.md", "configuration/technology-profiles.md",
                  "agents/agents-guide.md", "skills/skills-and-commands.md", "hooks/hooks-guide.md", "mcp/mcp-guide.md",
                  "security/security-and-governance.md", "troubleshooting/troubleshooting.md", "operations/operations-guide.md",
                  "operations/testing-and-validation.md", "operations/extending-the-framework.md", "operations/known-limitations.md",
                  "operations/maturity-assessment.md"]
        for t in topics:
            self.assertTrue((ROOT / "docs" / t).is_file(), t)

    def test_mermaid_blocks_are_balanced(self):
        for p in md_files():
            text = p.read_text(encoding="utf-8")
            self.assertEqual(text.count("```") % 2, 0, f"unbalanced code fence in {p.relative_to(ROOT)}")

    def test_changelog_and_license(self):
        self.assertIn("Unreleased", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
        self.assertIn("MIT", (ROOT / "LICENSE").read_text(encoding="utf-8"))

    def test_claude_md_is_concise(self):
        self.assertLess(len((ROOT / "CLAUDE.md").read_text(encoding="utf-8").splitlines()), 100)

    def test_every_agent_and_skill_is_documented(self):
        agents_doc = (ROOT / "docs/agents/agents-guide.md").read_text(encoding="utf-8") if (ROOT / "docs/agents/agents-guide.md").exists() else ""
        for p in (ROOT / ".claude/agents").glob("*.md"):
            self.assertIn(p.stem, agents_doc, f"{p.stem} not in agents guide")
        skills_doc = (ROOT / "docs/skills/skills-and-commands.md").read_text(encoding="utf-8") if (ROOT / "docs/skills/skills-and-commands.md").exists() else ""
        for p in (ROOT / ".claude/skills").iterdir():
            self.assertIn(f"`{p.name}`", skills_doc, f"{p.name} not in skills guide")

    def test_every_hook_script_is_documented(self):
        doc = (ROOT / "docs/hooks/hooks-guide.md").read_text(encoding="utf-8") if (ROOT / "docs/hooks/hooks-guide.md").exists() else ""
        for p in (ROOT / ".claude/hooks/scripts").glob("*.py"):
            if not p.name.startswith("_"):
                self.assertIn(p.name, doc, p.name)


if __name__ == "__main__":
    unittest.main()
