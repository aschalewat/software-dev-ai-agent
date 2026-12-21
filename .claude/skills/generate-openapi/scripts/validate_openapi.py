#!/usr/bin/env python3
"""Structural validator for OpenAPI 3.x documents (JSON or YAML). Not a replacement for Spectral/Redocly.

Checks: version, info, paths, unique operationIds, resolvable local $refs, responses present, success + error responses,
security on operations (when securitySchemes exist), problem schema presence (warning).
Exit 0 = no errors; 1 = errors; 2 = usage/YAML parser unavailable (reported as NOT EXECUTED).
"""
import json, sys

HTTP = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}


def load(path):
    text = open(path, encoding="utf-8").read()
    if path.endswith(".json"):
        return json.loads(text)
    try:
        import yaml
    except ImportError:
        print("NOT EXECUTED: PyYAML not installed; cannot parse YAML (JSON specs are still supported)")
        sys.exit(2)
    return yaml.safe_load(text)


def resolve(doc, ref):
    if not ref.startswith("#/"):
        return True
    cur = doc
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(cur, dict) or part not in cur:
            return False
        cur = cur[part]
    return True


def walk_refs(doc, node, errors, where="#"):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "$ref" and isinstance(v, str) and not resolve(doc, v):
                errors.append(f"unresolved $ref {v} at {where}")
            else:
                walk_refs(doc, v, errors, f"{where}/{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk_refs(doc, v, errors, f"{where}/{i}")


def validate(doc):
    errors, warnings = [], []
    if not isinstance(doc, dict):
        return ["document is not an object"], []
    if not str(doc.get("openapi", "")).startswith("3."):
        errors.append("missing or unsupported 'openapi' version (expected 3.x)")
    info = doc.get("info") or {}
    for f in ("title", "version"):
        if not info.get(f):
            errors.append(f"info.{f} is required")
    paths = doc.get("paths")
    if not isinstance(paths, dict) or not paths:
        errors.append("'paths' is missing or empty")
        paths = {}
    schemes = ((doc.get("components") or {}).get("securitySchemes")) or {}
    seen = {}
    for p, item in paths.items():
        if not p.startswith("/"):
            errors.append(f"path '{p}' must start with '/'")
        for m, op in (item or {}).items():
            if m not in HTTP:
                continue
            loc = f"{m.upper()} {p}"
            oid = op.get("operationId")
            if not oid:
                errors.append(f"{loc}: operationId missing")
            elif oid in seen:
                errors.append(f"{loc}: duplicate operationId '{oid}' (also {seen[oid]})")
            else:
                seen[oid] = loc
            resp = op.get("responses") or {}
            if not resp:
                errors.append(f"{loc}: no responses")
            codes = [str(c) for c in resp]
            if not any(c.startswith("2") for c in codes) and "default" not in codes:
                errors.append(f"{loc}: no 2xx response")
            if not any(c.startswith(("4", "5")) or c == "default" for c in codes):
                warnings.append(f"{loc}: no error responses documented")
            if schemes and "security" not in op and "security" not in doc:
                warnings.append(f"{loc}: no security requirement (public?)")
            if m in ("post", "put", "patch") and "requestBody" not in op:
                warnings.append(f"{loc}: no requestBody")
    if "Problem" not in ((doc.get("components") or {}).get("schemas") or {}):
        warnings.append("components.schemas.Problem (RFC 9457) not defined")
    walk_refs(doc, doc, errors)
    return errors, warnings


def main():
    if len(sys.argv) != 2:
        print("usage: validate_openapi.py <openapi.yaml|json>")
        return 2
    try:
        doc = load(sys.argv[1])
    except FileNotFoundError:
        print(f"file not found: {sys.argv[1]}")
        return 2
    except Exception as exc:
        print(f"ERROR: cannot parse document: {exc}")
        return 1
    errors, warnings = validate(doc)
    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("WARNING", w)
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
