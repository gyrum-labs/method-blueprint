#!/usr/bin/env python3
"""Duplicate the blueprint pack into a new project folder.

Usage: duplicate-project.py <destination> "<System Name>"

Copies method/blueprint/ (this folder's parent tree) to destination,
renames *.tmpl -> *.md, substitutes <SYSTEM_NAME> and <system-slug>.
Refuses non-empty destinations. Stdlib only.
"""
import pathlib
import re
import shutil
import sys

def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    dest = pathlib.Path(argv[1])
    name = argv[2]
    slug = slugify(name)
    src = pathlib.Path(__file__).resolve().parent
    if dest.exists() and any(dest.iterdir()):
        print(f"refusing non-empty destination: {dest}", file=sys.stderr)
        return 1
    dest = dest.resolve()
    if src.resolve() in dest.parents or dest == src.resolve():
        print("refusing destination inside blueprint source", file=sys.stderr)
        return 1
    if not (src / "03-implementation-rules").is_dir():
        print("ERROR: blueprint missing 03-implementation-rules/", file=sys.stderr)
        return 1
    dest.mkdir(parents=True, exist_ok=True)
    seen = {}
    for p in src.rglob("*"):
        if p.is_dir() or p.name in ("duplicate-project.py",) or "__pycache__" in p.parts:
            continue
        if any(part.startswith(".") for part in p.relative_to(src).parts):
            continue  # hidden files never copied
        if p.is_symlink():
            print(f"refusing symlink in blueprint: {p}", file=sys.stderr)
            return 1
        rel = p.relative_to(src)
        out_rel = pathlib.Path(str(rel).removesuffix(".tmpl"))
        target = dest / out_rel
        if out_rel in seen:
            print(f"output collision: {out_rel} from {seen[out_rel]} and {p}", file=sys.stderr)
            return 1
        seen[out_rel] = p
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            shutil.copyfile(p, target)  # binary passthrough verbatim
            continue
        text = text.replace("<SYSTEM_NAME>", name).replace("<system-slug>", slug)
        target.write_text(text)
    # 03-implementation-rules ships inside the blueprint (canonical) — fail fast if absent
    if not (dest / "03-implementation-rules").is_dir():
        print("ERROR: blueprint missing 03-implementation-rules/", file=sys.stderr)
        return 1
    print(f"blueprint duplicated -> {dest} (system={name!r}, slug={slug!r})")
    print("next: fill 01-spec/ per playbook steps 1-5; delete/replace README duplicate section")
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
