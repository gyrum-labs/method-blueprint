#!/usr/bin/env python3
"""Extract architecture facts from Go code (method tool).

Scans a Go module tree and emits Markdown: package map (doc comments),
internal import graph (Mermaid flowchart), and HTTP route table.
Generated sections are marked; hand-written narrative stays in
architecture.md and links here. Drift-check: re-run and diff.

Usage: arch-extract.py <module-root> [--out FILE]
Stdlib only.
"""
import pathlib
import re
import sys

GO_COMMENTS_OR_LITERALS = re.compile(
    r"(?P<comment>//[^\n]*|/\*[\s\S]*?\*/)"
    r'|"(?:\\.|[^"\\])*"'
    r'|`[^`]*`'
    r"|'(?:\\.|[^'\\])*'"
)

def strip_go_comments(text):
    # Preserve line boundaries and comment markers inside string literals.
    return GO_COMMENTS_OR_LITERALS.sub(
        lambda match: re.sub(r"[^\n]", " ", match[0]) if match.group("comment") else match[0],
        text,
    )

def package_doc(text):
    lines = text.splitlines()
    doc = []
    for ln in lines:
        s = ln.strip()
        if s.startswith("//"):
            line = s.lstrip("/").strip()
            if line == "Example:":
                break
            if line:
                doc.append(line)
            elif doc:
                break
        elif s == "":
            if doc:
                break
            continue
        elif s.startswith("package "):
            break
        else:
            break
    return " ".join(x for x in doc if x)

def go_imports(text):
    imports = set()
    declarations = re.findall(r"^import[ \t]+(\([^\n)]*\n.*?^[ \t]*\)|[^\n]+)", text, re.M | re.S)
    for declaration in declarations:
        body = declaration.strip().removeprefix("(")
        imports.update(path for _, path in re.findall(
            r'^[ \t]*(?:(?:\w+|\.)[ \t]+)?(["`])([\w./-]+)\1', body, re.M
        ))
    return imports

def resolve_imports(pkgs, module):
    import_paths = {module if rel == "." else f"{module}/{rel}": rel for rel in pkgs}
    for rel, entry in pkgs.items():
        imports = entry["imports"]
        if module:
            entry["imports"] = {import_paths[path] for path in imports if path in import_paths}
        else:
            entry["imports"] = {target for target in pkgs for path in imports if path.endswith("/" + target)}
        entry["imports"].discard(rel)

def check_direction(pkgs):
    """Structure-as-architecture: domain must not import adapters/cmd;
    dependency graph must be acyclic. Returns violation strings."""
    bad = []
    for rel in pkgs:
        if "domain" in rel.split("/"):
            for t in sorted(pkgs[rel]["imports"]):
                if "domain" not in t.split("/"):
                    bad.append(f"{rel} -> {t} (domain must not depend outward)")
    color = {}
    def dfs(u, stack):
        color[u] = 1
        for v in sorted(pkgs[u]["imports"]):
            if color.get(v) == 1:
                bad.append("cycle: " + " -> ".join(stack + [v]))
            elif color.get(v, 0) == 0:
                dfs(v, stack + [v])
        color[u] = 2
    for r in pkgs:
        if color.get(r, 0) == 0:
            dfs(r, [r])
    return bad


def main(argv):
    root = pathlib.Path(argv[1]).resolve() if len(argv) > 1 else pathlib.Path(".")
    go_files = sorted(p for p in root.rglob("*.go") if not p.name.endswith("_test.go") and "vendor" not in p.parts)
    mod_file = root / "go.mod"
    module = re.search(r'^module[ \t]+["`]?([^\s"`]+)', mod_file.read_text(), re.M) if mod_file.exists() else None
    pkgs = {}          # importpath-ish dir -> {doc, imports}
    funcs_by_dir = {}  # rel dir -> [{name, doc, sig}] exported funcs with doc comments
    routes = set()
    for f in go_files:
        text = f.read_text(errors="replace")
        code = strip_go_comments(text)
        m = re.search(r"^package (\w+)", code, re.M)
        if not m:
            continue
        rel = f.parent.relative_to(root)
        entry = pkgs.setdefault(str(rel), {"name": m.group(1), "doc": package_doc(text), "imports": set()})
        if not entry["doc"]:
            entry["doc"] = package_doc(text)
        entry["imports"].update(go_imports(code))
        lines = text.splitlines()
        for i, ln in enumerate(lines):
            fm = re.match(r"func (?:\(\w+ \*?\w+\) )?(\w+)\(", ln)
            if fm and fm.group(1)[0].isupper():
                doc_lines, j = [], i - 1
                while j >= 0 and lines[j].strip().startswith("//"):
                    doc_lines.append(lines[j].strip().lstrip("/").strip()); j -= 1
                doc_lines.reverse()
                funcs_by_dir.setdefault(str(rel), []).append(
                    {"name": fm.group(1), "doc": " ".join(doc_lines), "sig": ln.strip()[:120]})
        for pattern in re.findall(r'\bHandleFunc\(\s*"([^"]+)"', code):
            method, separator, path = pattern.partition(" ")
            routes.add((method, path.strip(), str(rel)) if separator else ("—", pattern, str(rel)))
        for meth, path in re.findall(r'\{"(GET|POST|PUT|DELETE|PATCH)",\s*"([^"]+)"\}', code):
            routes.add((meth, path, str(rel)))
        for meth, path in re.findall(r'RouteInfo\{"([A-Z]+)",\s*"([^"]+)"\}', code):
            routes.add((meth, path, str(rel)))
        for mname, path in re.findall(r'\{http\.Method(\w+),\s*"([^"]+)"', code):
            routes.add((mname.upper(), path, str(rel)))
    resolve_imports(pkgs, module.group(1) if module else "")
    if "--check" in argv:
        violations = check_direction(pkgs)
        for v in violations:
            print("ARCH-VIOLATION:", v)
        print(f"arch-check: {len(violations)} violation(s)")
        return 1 if violations else 0
    if "--json-out" in argv:
        import json as _json
        packages = []
        for rel in sorted(pkgs):
            e = pkgs[rel]
            proutes = [{"method": m, "path": pth} for (m, pth, r) in sorted(routes) if r == rel]
            packages.append({"path": rel, "short": rel.split("/")[-1], "doc": e["doc"],
                             "imports": sorted(e["imports"]), "routes": proutes, "route_count": len(proutes),
                             "functions": funcs_by_dir.get(rel, [])})
        cfg_path = root / "arch.json"
        mod_name = _json.loads(cfg_path.read_text()).get("system", root.name) if cfg_path.exists() else root.name
        pathlib.Path(argv[argv.index("--json-out") + 1]).write_text(_json.dumps({"module": mod_name, "packages": packages}, indent=1))
        return 0
    out = []
    out.append("<!-- GENERATED by method/arch-extract.py — do not hand-edit; re-run to refresh. -->")
    out.append("")
    arch_cfg = {}
    cfg_path = root / "arch.json"
    if cfg_path.exists():
        import json as _j
        arch_cfg = _j.loads(cfg_path.read_text())
    out.append(f"Module: `{arch_cfg.get('system', root.name)}` · packages: {len(pkgs)} · routes: {len(routes)}")
    out.append("")
    out.append("## Package map (doc comments)")
    out.append("")
    for rel in sorted(pkgs):
        e = pkgs[rel]
        doc = e["doc"] or "_(no package comment — add one: responsibility/invariants)_"
        out.append(f"- **`{rel}`** (`{e['name']}`) — {doc}")
    out.append("")
    out.append("## Internal dependency graph")
    out.append("")
    out.append("```mermaid")
    out.append("flowchart LR")
    def node(s):
        return re.sub(r"[^A-Za-z0-9]", "_", s)
    for rel in sorted(pkgs):
        out.append(f'    {node(rel)}["{rel}"]')
    for rel in sorted(pkgs):
        for target in sorted(pkgs[rel]["imports"]):
            out.append(f"    {node(rel)} --> {node(target)}")
    out.append("```")
    out.append("")
    out.append("## Route table (extracted)")
    out.append("")
    out.append("A dash marks a registration that leaves method selection to the handler.")
    out.append("")
    out.append("| Method | Path | Package |")
    out.append("|---|---|---|")
    for meth, path, rel in sorted(routes):
        out.append(f"| {meth} | `{path}` | `{rel}` |")
    out.append("")
    text = "\n".join(out)
    if "--out" in argv:
        pathlib.Path(argv[argv.index("--out") + 1]).write_text(text)
    else:
        sys.stdout.write(text)
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
