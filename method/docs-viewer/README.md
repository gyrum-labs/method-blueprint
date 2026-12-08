# docs-viewer (arch-viewer, method fork)

Zero-build static browser for this repo's Markdown: marked + highlight.js
+ Mermaid from CDN (pinned versions in `index.html`); offline it
degrades to plain text with a banner. No search/edit/auth — small is
the feature. Forked from warp's template and trimmed for `method/`:
no vendored lib fallbacks, no search index.

## Run

```bash
bash method/docs-viewer/serve.sh [port] [content_root]
# CONTENT_ROOT env also works. Default root = repo root.
# serve.sh regenerates _index.json first (gitignored output).
```

Open `http://localhost:<port>/method/docs-viewer/`. The viewer fetches
`../<path>` per `_index.json` (`root: ".."`), so the server must root
at the content root, above `method/`.

## Index

`update-index.py [content_root]` scans the content root for `.md`
files and writes `_index.json` beside itself. Committed index is NOT
used — serve.sh regenerates it (see `.gitignore`).
