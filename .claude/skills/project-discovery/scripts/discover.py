#!/usr/bin/env python3
"""Deterministic repository inventory for the project-discovery skill. Standard library only; read-only.

Usage: discover.py [--root PATH] [--max-files N]   -> prints JSON
"""
import argparse, json, os, platform, shutil, subprocess, sys
from collections import Counter

SKIP = {".git", "node_modules", "target", "build", "dist", ".venv", "venv", "__pycache__", ".idea", ".gradle", ".sdlc"}
LANG = {".java": "Java", ".kt": "Kotlin", ".py": "Python", ".js": "JavaScript", ".jsx": "JavaScript", ".ts": "TypeScript",
        ".tsx": "TypeScript", ".go": "Go", ".rs": "Rust", ".cs": "C#", ".rb": "Ruby", ".php": "PHP", ".sql": "SQL",
        ".dwl": "DataWeave", ".scala": "Scala"}
MANIFESTS = {"pom.xml": "maven", "build.gradle": "gradle", "build.gradle.kts": "gradle", "package.json": "npm",
             "requirements.txt": "pip", "pyproject.toml": "python", "Pipfile": "pipenv", "go.mod": "go",
             "Cargo.toml": "cargo", "composer.json": "composer", "Gemfile": "bundler", "mule-artifact.json": "mulesoft"}
CI = {".github/workflows": "github-actions", ".gitlab-ci.yml": "gitlab-ci", "Jenkinsfile": "jenkins", "azure-pipelines.yml": "azure-pipelines"}
TOOLS = ["java", "mvn", "gradle", "node", "npm", "python3", "pip", "docker", "git", "psql", "go", "claude"]


def tool_version(name):
    exe = shutil.which(name)
    if not exe:
        return None
    flag = {"java": "-version", "go": "version"}.get(name, "--version")
    try:
        r = subprocess.run([exe, flag], capture_output=True, text=True, timeout=5)
        out = [l.strip() for l in (r.stdout + r.stderr).splitlines()
               if l.strip() and not l.startswith(("Picked up", "---", "Welcome"))]
        return out[0][:120] if out else "installed"
    except Exception:
        return "installed"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--max-files", type=int, default=20000)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    langs, manifests, tests, docs, ci, docker, config, frameworks = Counter(), [], set(), [], [], [], [], set()
    n = 0
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP]
        rel = os.path.relpath(dp, root)
        if rel.startswith(".github" + os.sep + "workflows"):
            ci.append("github-actions")
        for f in fn:
            n += 1
            if n > a.max_files:
                break
            p = os.path.join(rel, f) if rel != "." else f
            ext = os.path.splitext(f)[1].lower()
            if ext in LANG:
                langs[LANG[ext]] += 1
            if f in MANIFESTS:
                manifests.append({"file": p, "ecosystem": MANIFESTS[f]})
            if f in CI:
                ci.append(CI[f])
            if f.startswith("Dockerfile") or f.startswith("docker-compose"):
                docker.append(p)
            if f.endswith(".md") and (rel == "." or rel.startswith("docs")):
                docs.append(p)
            if f.startswith(("application", "bootstrap")) and ext in (".yml", ".yaml", ".properties"):
                config.append(p)
            if any(s in p for s in ("/test/", "/tests/", "__tests__")) or f.endswith(("Test.java", "Tests.java", "IT.java", ".test.ts", ".test.js", ".spec.ts", ".spec.js")) or f.startswith("test_"):
                tests.add(os.path.dirname(p) or ".")
    # framework hints from manifests
    for m in manifests:
        try:
            text = open(os.path.join(root, m["file"]), encoding="utf-8", errors="ignore").read().lower()
        except OSError:
            continue
        for key, name in (("spring-boot", "Spring Boot"), ("hibernate", "Hibernate/JPA"), ("flyway", "Flyway"), ("junit", "JUnit"),
                          ("testcontainers", "Testcontainers"), ("react", "React"), ("@angular/core", "Angular"), ("express", "Express"),
                          ("fastapi", "FastAPI"), ("django", "Django"), ("flask", "Flask"), ("pytest", "pytest")):
            if key in text:
                frameworks.add(name)
    git = {}
    try:
        git["branch"] = subprocess.run(["git", "branch", "--show-current"], cwd=root, capture_output=True, text=True, timeout=5).stdout.strip()
        git["commits"] = subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=root, capture_output=True, text=True, timeout=5).stdout.strip() or "0"
    except Exception:
        pass
    empty = not langs and not manifests
    print(json.dumps({
        "root": root, "empty_repository": empty, "os": platform.platform(),
        "languages": dict(langs.most_common()), "manifests": manifests, "frameworks": sorted(frameworks),
        "test_locations": sorted(tests)[:30], "docs": sorted(docs)[:40], "ci": sorted(set(ci)), "docker": sorted(docker),
        "config_files": sorted(config)[:20], "git": git, "files_scanned": min(n, a.max_files),
        "tools": {t: tool_version(t) for t in TOOLS},
    }, indent=2))


if __name__ == "__main__":
    sys.exit(main())
