#!/usr/bin/env python3
"""Comment validator (form only, not truth).

Checks exported Go functions have doc comments in template form:
  // Name verb-phrase doing what. Inputs: ... Returns: ...
Rules (report counts; --strict fails on missing/misnamed docs):
  missing   exported func with no preceding comment block
  misnamed  comment's first line does not start with the func name
  thin      no "Inputs:"/"Returns:" lines (warning class, never strict-fails)
Usage: check-comments.py <module-root> [--strict]
Exit: 0 ok/warn-only, 1 strict violations, 2 bad root.
"""
import pathlib
import re
import sys

def scan(root):
    missing, misnamed, thin, total = [], [], [], 0
    for f in sorted(root.rglob("*.go")):
        if "_test.go" in f.name or "vendor" in f.parts:
            continue
        lines = f.read_text(errors="replace").splitlines()
        rel = f.relative_to(root)
        for i, ln in enumerate(lines):
            m = re.match(r"func (?:\(\w+ \*?\w+\) )?(\w+)\(", ln)
            if not m or not m.group(1)[0].isupper() or m.group(1) == "main":
                continue
            total += 1
            block, j = [], i - 1
            while j >= 0 and lines[j].strip().startswith("//"):
                block.append(lines[j].strip().lstrip("/").strip()); j -= 1
            block.reverse()
            if not block:
                missing.append(f"{rel}:{i+1} {m.group(1)}")
            elif not block[0].startswith(m.group(1)):
                misnamed.append(f"{rel}:{i+1} {m.group(1)}")
            elif not any("Inputs:" in b for b in block) or not any("Returns:" in b for b in block):
                thin.append(f"{rel}:{i+1} {m.group(1)}")
    return total, missing, misnamed, thin

def main(argv):
    if len(argv) < 2 or not pathlib.Path(argv[1]).is_dir():
        print("usage: check-comments.py <module-root> [--strict]", file=sys.stderr)
        return 2
    total, missing, misnamed, thin = scan(pathlib.Path(argv[1]).resolve())
    print(f"exported funcs: {total} · missing doc: {len(missing)} · misnamed: {len(misnamed)} · thin (no Inputs/Returns): {len(thin)}")
    for label, items in (("MISSING", missing), ("MISNAMED", misnamed), ("THIN", thin)):
        for it in items[:15]:
            print(f"  {label} {it}")
        if len(items) > 15:
            print(f"  {label} … +{len(items)-15} more")
    if "--strict" in argv and (missing or misnamed):
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
