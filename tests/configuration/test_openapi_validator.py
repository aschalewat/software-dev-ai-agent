import json, subprocess, sys, tempfile, unittest
from pathlib import Path
from _helpers import ROOT

V = ROOT / ".claude/skills/generate-openapi/scripts/validate_openapi.py"
GOOD = {"openapi": "3.1.0", "info": {"title": "t", "version": "1"},
        "paths": {"/orders": {"get": {"operationId": "listOrders", "responses": {"200": {"description": "ok", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Problem"}}}}, "500": {"description": "err"}}}}},
        "components": {"schemas": {"Problem": {"type": "object"}}}}


def run(doc):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "o.json"; p.write_text(json.dumps(doc), encoding="utf-8")
        return subprocess.run([sys.executable, str(V), str(p)], capture_output=True, text=True, encoding="utf-8", errors="replace")


class OpenApiValidatorTests(unittest.TestCase):
    def test_valid_document_passes(self):
        self.assertEqual(run(GOOD).returncode, 0)

    def test_missing_operation_id_and_bad_ref_fail(self):
        bad = json.loads(json.dumps(GOOD))
        del bad["paths"]["/orders"]["get"]["operationId"]
        bad["paths"]["/orders"]["get"]["responses"]["200"]["content"]["application/json"]["schema"]["$ref"] = "#/components/schemas/Nope"
        r = run(bad)
        self.assertEqual(r.returncode, 1)
        self.assertIn("operationId missing", r.stdout)
        self.assertIn("unresolved $ref", r.stdout)

    def test_not_openapi_fails(self):
        self.assertEqual(run({"hello": "x"}).returncode, 1)
