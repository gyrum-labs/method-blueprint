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

def package_doc(text):
    lines = text.splitlines()
    doc = []
    for ln in lines:
        s = ln.strip()
        if s.startswith("//"):
            doc.append(s.lstrip("/").strip())
        elif s == "":
            if doc:
                break
            continue
        elif s.startswith("package "):
            break
        else:
            break
    return " ".join(x for x in doc if x)

def check_direction(pkgs):
    """Structure-as-architecture: domain must not import adapters/cmd;
    dependency graph must be acyclic. Returns violation strings."""
    def targets(rel):
        out = set()
        for imp in pkgs[rel]["imports"]:
            tail = imp.split("/")[-1]
            out |= {r for r in pkgs if r.endswith(tail) or tail in r.split("/")}
        return out - {rel}
    bad = []
    for rel in pkgs:
        if "domain" in rel.split("/"):
            for t in targets(rel):
                if "domain" not in t.split("/"):
                    bad.append(f"{rel} -> {t} (domain must not depend outward)")
    color = {}
    def dfs(u, stack):
        color[u] = 1
        for v in targets(u):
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
    go_files = [p for p in root.rglob("*.go") if "_test.go" not in p.name and "vendor" not in p.parts]
    pkgs = {}          # importpath-ish dir -> {doc, imports}
    funcs_by_dir = {}  # rel dir -> [{name, doc, sig}] exported funcs with doc comments
    routes = []
    for f in go_files:
        text = f.read_text(errors="replace")
        m = re.search(r"^package (\w+)", text, re.M)
        if not m:
            continue
        imp = re.findall(r'"([\w./-]+)"', "\n".join(
            ln for ln in text.splitlines() if "import" in ln or (ln.strip().startswith('"') and "/" in ln)))
        rel = f.parent.relative_to(root)
        entry = pkgs.setdefault(str(rel), {"name": m.group(1), "doc": package_doc(text), "imports": set()})
        if not entry["doc"]:
            entry["doc"] = package_doc(text)
        for i in imp:
            if "/" in i and not i.startswith(("net", "os", "fmt", "strings", "errors", "context", "time", "sync", "sort", "slices", "maps", "math", "io", "path", "regexp", "strconv", "bytes", "encoding", "crypto", "database", "unicode")):
                entry["imports"].add(i)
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
        for meth, path in re.findall(r'HandleFunc\("([A-Z]+) ([^"]+)"', text):
            routes.append((meth, path, str(rel)))
        for meth, path in re.findall(r'\{"(GET|POST|PUT|DELETE|PATCH)",\s*"([^"]+)"\}', text):
            routes.append((meth, path, str(rel)))
        for meth, path in re.findall(r'RouteInfo\{"([A-Z]+)",\s*"([^"]+)"\}', text):
            routes.append((meth, path, str(rel)))
        for mname, path in re.findall(r'\{http\.Method(\w+),\s*"([^"]+)"', text):
            routes.append((mname.upper(), path, str(rel)))
    if "--check" in argv:
        violations = check_direction(pkgs)
        for v in violations:
            print("ARCH-VIOLATION:", v)
        print(f"arch-check: {len(violations)} violation(s)")
        return 1 if violations else 0
    if "--json-out" in argv:
        import json as _json
        def resolve(imp):
            tail = imp.split("/")[-1]
            return [r for r in pkgs if r.endswith(tail) or tail in r.split("/")]
        packages = []
        for rel in sorted(pkgs):
            e = pkgs[rel]
            dests = sorted({t for imp in e["imports"] for t in resolve(imp) if t != rel})
            proutes = [{"method": m, "path": pth} for (m, pth, r) in sorted(set(routes)) if r == rel]
            packages.append({"path": rel, "short": rel.split("/")[-1], "doc": e["doc"],
                             "imports": dests, "routes": proutes, "route_count": len(proutes),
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
        for imp in sorted(pkgs[rel]["imports"]):
            tail = imp.split("/")[-1]
            targets = [r for r in pkgs if r.endswith(tail) or tail in r.split("/")]
            for t in targets:
                if t != rel:
                    out.append(f"    {node(rel)} --> {node(t)}")
    out.append("```")
    out.append("")
    out.append("## Route table (extracted)")
    out.append("")
    out.append("| Method | Path | Package |")
    out.append("|---|---|---|")
    for meth, path, rel in sorted(set(routes)):
        out.append(f"| {meth} | `{path}` | `{rel}` |")
    out.append("")
    text = "\n".join(out)
    if "--out" in argv:
        pathlib.Path(argv[argv.index("--out") + 1]).write_text(text)
    else:
        print(text)
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
