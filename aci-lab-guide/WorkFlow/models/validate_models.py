#!/usr/bin/env python3
"""Validate WorkFlow YAML models: parse, required keys, placeholder credentials,
and refuse private lab IPs / org identifiers that must not appear."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("PyYAML is required: pip install pyyaml", file=sys.stderr)
    sys.exit(2)

FORBIDDEN_IP = re.compile(r"\b192\.168\.10\.")
FORBIDDEN_ORG = re.compile(r"\b708702\b")
PASSWORD_ASSIGN = re.compile(r"password\s*:\s*['\"]?(?!\{\{|<placeholder|placeholder)(\S+)", re.I)
REQUIRED_TOP = ("module", "source_page", "track")


def walk_strings(obj, path="$"):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk_strings(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_strings(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        yield path, obj


def main():
    ap = argparse.ArgumentParser(description="Validate ACI Lab Guide WorkFlow models")
    ap.add_argument("--models", default=str(Path(__file__).resolve().parent))
    args = ap.parse_args()
    root = Path(args.models)
    files = sorted(root.rglob("*.yaml"))
    errors = []
    if not files:
        print(f"No YAML files under {root}", file=sys.stderr)
        return 1
    for f in files:
        text = f.read_text()
        try:
            data = yaml.safe_load(text)
        except yaml.YAMLError as e:
            errors.append(f"{f}: YAML parse error: {e}")
            continue
        if data is None:
            errors.append(f"{f}: empty document")
            continue
        rel = f.relative_to(root)
        if "modules/" in str(rel):
            for key in REQUIRED_TOP:
                if key not in data:
                    errors.append(f"{rel}: missing key {key}")
        for path, s in walk_strings(data):
            if FORBIDDEN_IP.search(s):
                errors.append(f"{rel}: forbidden private lab IP at {path}")
            if FORBIDDEN_ORG.search(s):
                errors.append(f"{rel}: forbidden org identifier at {path}")
        for m in PASSWORD_ASSIGN.finditer(text):
            val = m.group(1).strip().strip("'\"")
            if val and not val.startswith("{{") and "placeholder" not in val.lower():
                errors.append(f"{rel}: non-placeholder password value")
    print(f"Checked {len(files)} YAML files under {root}")
    for e in errors:
        print("ERROR:", e)
    if errors:
        print(f"{len(errors)} error(s)")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
