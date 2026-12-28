import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
from _helpers import ROOT

ACC = ROOT / "scripts" / "accelerator"
EXAMPLE = ROOT / "accelerator" / "engagement.example.json"
SERVER = ROOT / "mcp" / "servers" / "sdlc-ledger" / "server.py"


def run(*args, cwd=None):
    return subprocess.run([sys.executable, str(ACC), *map(str, args)], capture_output=True, text=True, timeout=180, cwd=cwd)


def example():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


class ValidateTests(unittest.TestCase):
    def check(self, cfg):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "c.json"
            p.write_text(json.dumps(cfg), encoding="utf-8")
            return run("validate", p)

    def test_example_is_valid(self):
        r = run("validate", EXAMPLE)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_minimal_config_is_valid(self):
        self.assertEqual(self.check({"engagement": {"id": "demo"}, "stack": {"profile": "nodejs"}}).returncode, 0)

    def test_rejections(self):
        cases = {
            "unknown property": lambda c: c.update(bogus=1),
            "unknown profile": lambda c: c["stack"].update(profile="cobol"),
            "bad slug": lambda c: c["engagement"].update(id="Bad Id"),
            "unknown agent": lambda c: c["models"]["agents"].update(nobody="opus"),
            "bad model": lambda c: c["models"].update(default="gpt"),
            "broad allow": lambda c: c["permissions"].update(extra_allow=["Bash(*)"]),
            "bare allow": lambda c: c["permissions"].update(extra_allow=["Bash"]),
            "default branch unprotected": lambda c: c["git"].update(protected_branches=["release/*"]),
            "critical must be 0": lambda c: c["quality"].update(max_open_critical=2),
            "coverage out of range": lambda c: c["quality"].update(coverage_line_pct=120),
            "unknown mcp": lambda c: c["mcp"].update(enable=["nope"]),
            "unknown skill": lambda c: c["evals"].update(entry_skill="nope"),
            "forward dependency": lambda c: c["evals"].update(plan=[{"title": "a", "agent": "business-analyst", "depends": [2]}, {"title": "b", "agent": "solution-architect", "depends": [1]}]),
        }
        for name, mutate in cases.items():
            cfg = copy.deepcopy(example())
            mutate(cfg)
            self.assertEqual(self.check(cfg).returncode, 1, name)


class InitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "eng"
        cls.result = run("init", EXAMPLE, "--target", cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def read(self, rel):
        return (self.out / rel).read_text(encoding="utf-8")

    def test_init_succeeds(self):
        self.assertEqual(self.result.returncode, 0, self.result.stderr)

    def test_models_applied(self):
        self.assertRegex(self.read(".claude/agents/solution-architect.md"), r"(?m)^model: opus$")
        self.assertRegex(self.read(".claude/agents/software-developer.md"), r"(?m)^model: sonnet$")
        self.assertRegex(self.read(".claude/agents/software-engineering-orchestrator.md"), r"(?m)^model: inherit$")

    def test_settings_and_gates_applied(self):
        s = json.loads(self.read(".claude/settings.json"))
        self.assertEqual(s["env"]["SDLC_PROTECTED_BRANCHES"], "main,release/*")
        self.assertIn("Bash(uv run pytest *)", s["permissions"]["allow"])
        self.assertIn("Bash(git push *)", s["permissions"]["ask"])
        g = json.loads(self.read("config/quality-gates/default.json"))
        self.assertEqual(g["thresholds"]["coverage_line_pct"], 85)
        self.assertEqual(g["thresholds"]["max_open_critical"], 0)

    def test_generated_assets(self):
        self.assertIn("inventory-api", self.read(".claude/rules/engagement.md"))
        self.assertIn("**SKU**", self.read(".claude/rules/engagement.md"))
        case = json.loads(self.read("evals/cases/inventory-api.json"))
        self.assertEqual(case["expected_ready_first"], ["T-001"])
        self.assertEqual(case["expected_ready_after_1_2"], ["T-003", "T-004"])
        self.assertIn("/design-software", self.read("examples/requests/inventory-api.md"))
        self.assertEqual(set(json.loads(self.read(".mcp.json"))["mcpServers"]), {"github", "sdlc-ledger"})

    def test_ledger_initialised_with_profile_and_commands(self):
        project = json.loads(self.read(".sdlc/state/project.json"))
        self.assertEqual((project["project_id"], project["profile"]), ("inventory-api", "python"))
        self.assertEqual(project["commands"]["test"], "python3 -m pytest")

    def test_framework_only_material_is_not_copied(self):
        for rel in ("scripts/accelerator", "accelerator", "tests/accelerator", "evals/cases/build-software.json",
                    "examples/requests/library-loans-build-software.md", ".claude/settings.local.json"):
            self.assertFalse((self.out / rel).exists(), rel)

    def test_rerun_never_overwrites(self):
        marker = self.out / "README.md"
        marker.write_text("mine", encoding="utf-8")
        r = run("init", EXAMPLE, "--target", self.out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(marker.read_text(encoding="utf-8"), "mine")
        self.assertIn("0 written", r.stdout)


class SafetyTests(unittest.TestCase):
    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "x"
            r = run("init", EXAMPLE, "--target", target, "--dry-run")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertFalse(target.exists())

    def test_target_inside_framework_is_refused(self):
        r = run("init", EXAMPLE, "--target", ROOT / "tmp-accelerator-out", "--dry-run")
        self.assertEqual(r.returncode, 2)

    def test_invalid_config_writes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "bad.json"
            bad.write_text('{"engagement": {"id": "x"}}', encoding="utf-8")
            r = run("init", bad, "--target", Path(d) / "out")
            self.assertEqual(r.returncode, 1)
            self.assertFalse((Path(d) / "out").exists())

    def test_manifest_paths_exist(self):
        m = json.loads((ROOT / "accelerator" / "manifest.json").read_text(encoding="utf-8"))
        for rel in m["payload"] + m["exclude"] + [p for a in m["assets"] for p in a["paths"]]:
            self.assertTrue((ROOT / rel).exists(), rel)


class LedgerMcpServerTests(unittest.TestCase):
    def talk(self, messages, root):
        import os
        env = {**os.environ, "SDLC_ROOT": str(root)}
        r = subprocess.run([sys.executable, str(SERVER)], input="\n".join(json.dumps(m) if not isinstance(m, str) else m for m in messages) + "\n",
                           capture_output=True, text=True, env=env, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        return [json.loads(line) for line in r.stdout.splitlines()]

    def project(self, d):
        env = {"SDLC_ROOT": d, "CLAUDE_PROJECT_DIR": d}
        import os
        e = {**os.environ, **env}
        for args in (["init", "--project", "t", "--profile", "python"], ["task", "create", "--title", "Req", "--agent", "business-analyst"]):
            subprocess.run([sys.executable, str(ROOT / "scripts" / "sdlc"), *args], env=e, check=True, capture_output=True, timeout=60)

    def test_protocol_and_tools(self):
        with tempfile.TemporaryDirectory() as d:
            self.project(d)
            out = self.talk([
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "sdlc_task_ready", "arguments": {}}},
                {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "sdlc_task_show", "arguments": {"task_id": "T-001"}}},
                {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "sdlc_gate_status", "arguments": {}}},
            ], d)
        by_id = {m["id"]: m for m in out}
        self.assertEqual(len(out), 5, "notifications must not be answered")
        self.assertEqual(by_id[1]["result"]["protocolVersion"], "2025-03-26")
        names = {t["name"] for t in by_id[2]["result"]["tools"]}
        self.assertEqual(names, {"sdlc_task_list", "sdlc_task_ready", "sdlc_task_show", "sdlc_gate_status", "sdlc_config_get"})
        self.assertTrue(all(t["annotations"]["readOnlyHint"] for t in by_id[2]["result"]["tools"]))
        self.assertIn("T-001", by_id[3]["result"]["content"][0]["text"])
        self.assertFalse(by_id[4]["result"]["isError"])
        self.assertFalse(by_id[5]["result"]["isError"], by_id[5])

    def test_bad_input_is_rejected_without_running_anything(self):
        with tempfile.TemporaryDirectory() as d:
            out = self.talk([
                {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "sdlc_task_show", "arguments": {"task_id": "T-001; touch pwned"}}},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "sdlc_gate_approve", "arguments": {}}},
                {"jsonrpc": "2.0", "id": 3, "method": "nope"},
                "not json",
            ], d)
            self.assertFalse((Path(d) / "pwned").exists())
        self.assertTrue(out[0]["result"]["isError"])
        self.assertEqual(out[1]["error"]["code"], -32602)
        self.assertEqual(out[2]["error"]["code"], -32601)
        self.assertEqual(out[3]["error"]["code"], -32700)

    def test_no_write_tools_exposed(self):
        src = SERVER.read_text(encoding="utf-8")
        for forbidden in ('"approve"', '"waive"', '"record"', '"create"', '"update"'):
            self.assertNotIn(forbidden, src)


if __name__ == "__main__":
    unittest.main()
