#!/usr/bin/env python3
"""Regenerate _index.json for the arch-viewer.

Usage: update-index.py [content_root]
Root defaults to the repo root (two levels above this script's dir:
<root>/method/docs-viewer/). Writes _index.json beside this script.
"""
import json
import pathlib
import sys

def main():
    here = pathlib.Path(__file__).resolve().parent
    root = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else here.parent.parent
    skip_dirs = {".git", "node_modules", "lib", "docs-viewer"}
    def tree(d):
        nodes = []
        for p in sorted(d.iterdir(), key=lambda x: (x.is_file(), x.name)):
            if p.name.startswith(".") or p.name in skip_dirs:
                continue
            if p.is_dir():
                kids = tree(p)
                if kids:
                    nodes.append({"type": "dir", "name": p.name, "children": kids})
            elif p.suffix == ".md":
                nodes.append({"type": "file", "name": p.name, "path": str(p.relative_to(root))})
        return nodes
    (here / "_index.json").write_text(json.dumps({"root": "..", "tree": tree(root)}, indent=2) + "\n")
    print("index regenerated")

if __name__ == "__main__":
    main()
