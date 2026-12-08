#!/usr/bin/env python3
"""Golden-rules checker: executable form of the keeping-it-skinny rules
(docs/warp-actions-architecture.md §9), generic over any Go repo layout.

Usage:
  python3 check.py [--root DIR] [--rules rules.json] [--format text|json]

Exit 0 = all rules satisfied; 1 = findings (printed as RULE path:line: msg).
This file + rules.json are the persisted source of truth — do not lose them.
"""
import json
import re
import sys
from pathlib import Path


def load_rules(path):
    return json.loads(Path(path).read_text())["rules"]


def glob_to_regex(pat):
    """Glob → regex with `**/` = zero or more path segments, `*` = within segment."""
    out, i = "", 0
    while i < len(pat):
        if pat.startswith("**/", i):
            out += "(?:.*/)?"
            i += 3
        elif pat.startswith("**", i):
            out += ".*"
            i += 2
        elif pat[i] == "*":
            out += "[^/]*"
            i += 1
        elif pat[i] == "?":
            out += "[^/]"
            i += 1
        else:
            out += re.escape(pat[i])
            i += 1
    return re.compile("^" + out + "$")


def iter_files(root, glob):
    root = Path(root)
    rx = glob_to_regex(glob)
    return sorted(p for p in root.rglob("*") if p.is_file() and rx.match(p.relative_to(root).as_posix()))


def is_test(path):
    return path.name.endswith("_test.go") or path.name.endswith("_test.py")


def read_lines(path):
    return path.read_text(errors="replace").splitlines()


def go_imports(lines):
    """Yield (lineno, import_path) for Go import specs (single + block)."""
    in_block = False
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith("import ("):
            in_block = True
            continue
        if in_block and s == ")":
            in_block = False
            continue
        m = re.match(r'import\s+(?:[\w.]+\s+)?"([^"]+)"', s)
        if m:
            yield i, m.group(1)
        elif in_block:
            m = re.match(r'(?:[\w.]+\s+)?"([^"]+)"', s)
            if m:
                yield i, m.group(1)


def check(root, rules):
    findings = []

    def add(rule_id, path, line, msg):
        findings.append({"rule": rule_id, "path": str(path), "line": line, "message": msg})

    for rule in rules:
        rid, typ, glob = rule["id"], rule["type"], rule["path_glob"]
        files = iter_files(root, glob)
        if typ == "forbidden_imports":
            for f in files:
                if is_test(f):
                    continue
                for lineno, imp in go_imports(read_lines(f)):
                    for bad in rule["imports"]:
                        want = bad.strip('"')
                        seg = "/" + imp.strip("/") + "/"
                        if imp == want or imp.startswith(want + "/") or ("/" + want + "/") in seg or imp.endswith("/" + want):
                            add(rid, f.relative_to(root), lineno, f"forbidden import {imp!r}")
        elif typ == "forbidden_text":
            for f in files:
                if is_test(f):
                    continue
                for lineno, line in enumerate(read_lines(f), 1):
                    for pat in rule["patterns"]:
                        if re.search(pat, line):
                            add(rid, f.relative_to(root), lineno, f"pattern {pat!r} matched")
        elif typ == "max_file_lines":
            for f in files:
                if is_test(f):
                    continue
                n = len(read_lines(f))
                if n > rule["max"]:
                    add(rid, f.relative_to(root), 0, f"{n} lines exceeds max {rule['max']}")
        elif typ == "total_lines":
            total = sum(len(read_lines(f)) for f in files if not is_test(f))
            if not [f for f in files if not is_test(f)]:
                add(rid, ".", 0, "no files matched path_glob (vacuous pass refused)")
            elif total > rule["max"]:
                add(rid, ".", 0, f"total non-test lines {total} exceeds budget {rule['max']}")
        elif typ == "requires_sibling_test":
            dirs = sorted({f.parent for f in files if not is_test(f)})
            if not dirs:
                add(rid, ".", 0, "no files matched path_glob (vacuous pass refused)")
            for d in dirs:
                tests = list(d.glob("*_test.go")) + list(d.glob("*_test.py"))
                real = any(re.search(r"func Test", t.read_text(errors="replace")) or "def test_" in t.read_text(errors="replace") for t in tests)
                if not real:
                    add(rid, d.relative_to(root), 0, "domain package has no real test functions (stub tests don't count)")
        else:
            raise ValueError(f"unknown rule type {typ!r} in {rid}")
    return findings


def main(argv):
    root, rules_path, fmt = ".", Path(__file__).with_name("rules.json"), "text"
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--root":
            root = argv[i + 1]; i += 2
        elif a == "--rules":
            rules_path = Path(argv[i + 1]); i += 2
        elif a == "--format":
            fmt = argv[i + 1]; i += 2
        else:
            print(f"unknown argument: {a}", file=sys.stderr)
            return 2
    findings = check(root, load_rules(rules_path))
    if fmt == "json":
        print(json.dumps({"findings": findings}, indent=2))
    else:
        for f in findings:
            loc = f"{f['path']}:{f['line']}" if f["line"] else f["path"]
            print(f"{f['rule']} {loc}: {f['message']}")
        if findings:
            print(f"{len(findings)} golden-rule finding(s) — fix or amend the spec (see README.md)")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
