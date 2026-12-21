"""Shared test helpers (standard library only)."""
import json, os, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOKS = ROOT / ".claude" / "hooks" / "scripts"
SDLC = ROOT / "scripts" / "sdlc"

try:
    import yaml
    HAVE_YAML = True
except ImportError:  # pragma: no cover
    yaml = None
    HAVE_YAML = False

needs_yaml = unittest.skipUnless(HAVE_YAML, "MISSING DEPENDENCY: PyYAML not installed (python -m pip install -r requirements-dev.txt)")
needs_git = unittest.skipUnless(shutil.which("git"), "NOT EXECUTED: git not installed")


def frontmatter(path):
    text = Path(path).read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{path}: frontmatter must start on line 1"
    end = text.index("\n---", 4)
    return yaml.safe_load(text[4:end]), text[end + 4:]


def run_hook(script, payload, project, env=None, raw=None, hooks_dir=HOOKS):
    e = {**os.environ, "CLAUDE_PROJECT_DIR": str(project), "SDLC_HOOKS_DRY_RUN": "0"}
    for k in ("SDLC_HOOK_TEST_ON_STOP", "SDLC_HOOK_LINT", "SDLC_HOOK_ACTIVE"):
        e.pop(k, None)
    e.update(env or {})
    args = [sys.executable, str(Path(hooks_dir) / script)]
    r = subprocess.run(args, input=raw if raw is not None else json.dumps(payload), capture_output=True, text=True, encoding="utf-8", errors="replace", env=e, timeout=60)
    out = None
    if r.stdout.strip().startswith("{"):
        try:
            out = json.loads(r.stdout)
        except ValueError:
            pass
    return r.returncode, r.stdout, r.stderr, out


def run_scoped(script, payload, project, scope_args, env=None):
    e = {**os.environ, "CLAUDE_PROJECT_DIR": str(project), "SDLC_HOOKS_DRY_RUN": "0", **(env or {})}
    r = subprocess.run([sys.executable, str(HOOKS / script), *scope_args], input=json.dumps(payload),
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=e, timeout=30)
    out = json.loads(r.stdout) if r.stdout.strip().startswith("{") else None
    return r.returncode, r.stdout, r.stderr, out


def decision(out):
    return ((out or {}).get("hookSpecificOutput") or {}).get("permissionDecision")


def sdlc(project, *args, env=None):
    e = {**os.environ, "SDLC_ROOT": str(project), "CLAUDE_PROJECT_DIR": str(project), **(env or {})}
    return subprocess.run([sys.executable, str(SDLC), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", env=e, timeout=120)


class TmpProject(unittest.TestCase):
    """Creates an isolated project directory per test."""
    def setUp(self):
        self._d = tempfile.TemporaryDirectory()
        self.proj = Path(self._d.name)
        self.addCleanup(self._d.cleanup)

    def audit_text(self):
        p = self.proj / ".sdlc" / "audit" / "audit.jsonl"
        return p.read_text(encoding="utf-8") if p.exists() else ""

    def init_sdlc(self):
        r = sdlc(self.proj, "init", "--project", "t", "--profile", "java-enterprise")
        self.assertEqual(r.returncode, 0, r.stderr)


# runtime-built fake credentials (never stored literally in the repository)
FAKE_AWS = "AKIA" + "QWERTYUIOPASDFGH"
FAKE_GH = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"
