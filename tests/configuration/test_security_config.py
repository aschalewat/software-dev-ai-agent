import json, re, subprocess, sys, unittest
from _helpers import ROOT, FAKE_AWS

sys.path.insert(0, str(ROOT / ".claude/hooks/scripts"))
import _lib


class SecurityConfigTests(unittest.TestCase):
    def test_security_configs_load_and_patterns_compile(self):
        for name in ("secret-patterns", "command-policy", "protected-paths"):
            d = json.loads((ROOT / f"config/security/{name}.json").read_text(encoding="utf-8"))
            self.assertEqual(d["version"], 1)
        for k in ("patterns", "deny", "ask"):
            for sect in ("secret-patterns", "command-policy"):
                for item in json.loads((ROOT / f"config/security/{sect}.json").read_text(encoding="utf-8")).get(k, []):
                    re.compile(item["regex"])
                    self.assertTrue(item.get("id"))

    def test_secret_detector_catches_common_credentials(self):
        samples = [FAKE_AWS, "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8", "-----BEGIN RSA " + "PRIVATE KEY-----",
                   "sk-ant-" + "api03-abcdefghijklmnopqrstuvwxyz0123", 'password = "Tr0ub4dor&3xyz"',
                   "postgres://admin:hunter2pass@db.corp.local:5432/app"]
        for s in samples:
            self.assertTrue(_lib.find_secrets(s), s[:12])

    def test_secret_detector_ignores_placeholders(self):
        for s in ("password = ${DB_PASSWORD}", 'api_key = "changeme-example-key"', "AKIAIOSFODNN7EXAMPLE", "token=<your-token>"):
            self.assertEqual(_lib.find_secrets(s), [], s)

    def test_redact_removes_values(self):
        self.assertNotIn(FAKE_AWS, _lib.redact(f"key {FAKE_AWS} end"))

    def test_repository_contains_no_secrets(self):
        r = subprocess.run([sys.executable, "-c", "pass"], capture_output=True)  # interpreter sanity
        hits = []
        for p in ROOT.rglob("*"):
            if not p.is_file() or any(x in p.parts for x in (".git", "__pycache__", ".sdlc")):
                continue
            if p.suffix in (".png", ".pyc"):
                continue
            try:
                t = p.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            if p.name in ("secret-patterns.json",):
                continue
            h = _lib.find_secrets(t)
            if h and "tests" not in p.parts:
                hits.append((str(p.relative_to(ROOT)), h))
        self.assertEqual(hits, [])

    def test_mcp_examples_have_no_inline_credentials(self):
        for f in (ROOT / "mcp/examples").glob("*.json"):
            self.assertEqual(_lib.find_secrets(f.read_text(encoding="utf-8")), [], f.name)

    def test_no_wildcard_trust_settings(self):
        text = (ROOT / ".claude/settings.json").read_text(encoding="utf-8")
        for bad in ("enableAllProjectMcpServers", "bypassPermissions", "dangerously", "skipDangerous"):
            self.assertNotIn(bad, text)

    def test_policy_documents_every_destructive_class(self):
        ids = {r["id"] for r in json.loads((ROOT / "config/security/command-policy.json").read_text(encoding="utf-8"))["deny"]}
        for needed in ("rm-recursive-root", "git-force-push", "sql-drop", "pipe-to-shell", "read-secret-file", "sudo", "infra-destroy"):
            self.assertIn(needed, ids)


if __name__ == "__main__":
    unittest.main()


class SecretPatternReviewRegressions(unittest.TestCase):
    def test_placeholder_marker_only_applies_to_the_value_not_the_line(self):
        self.assertTrue(_lib.find_secrets("if (a<b) token = \"" + "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8" + "\""))
        self.assertTrue(_lib.find_secrets(FAKE_AWS + " // fake? no, real-looking"))

    def test_prefixed_names_and_unquoted_values_detected(self):
        for s in ('DB_PASSWORD="abcdefghij"', 'user_password = "abcdefghij"', "export API_SECRET=abcdefghijklmnop1234",
                  "Authorization: Bearer " + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6", "sk_live_" + "abcdefghijklmnopqrstuvwx"):
            self.assertTrue(_lib.find_secrets(s), s)

    def test_empty_template_values_are_not_flagged(self):
        self.assertEqual(_lib.find_secrets("GITHUB_PERSONAL_ACCESS_TOKEN=\nGITLAB_PERSONAL_ACCESS_TOKEN=\n"), [])
