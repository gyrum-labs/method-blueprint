#!/usr/bin/env bash
# Arch-viewer server (method fork, hardened): loopback bind only,
# no directory listings, dotfiles/symlink-escapes refused.
#   bash method/docs-viewer/serve.sh [port] [content_root]
# CONTENT_ROOT env overrides auto-detected repo root.
set -euo pipefail
PORT="${1:-8080}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="${2:-${CONTENT_ROOT:-$(dirname "$(dirname "$SCRIPT_DIR")")}}"
python3 "$SCRIPT_DIR/update-index.py" "$ROOT" >/dev/null
cd "$ROOT"
echo "Serving $ROOT at http://127.0.0.1:$PORT/ (loopback only)"
echo "Open: http://127.0.0.1:$PORT/method/docs-viewer/"
exec python3 - "$PORT" "$ROOT" <<'PY'
import http.server, pathlib, sys
port, root = int(sys.argv[1]), pathlib.Path(sys.argv[2]).resolve()
class H(http.server.SimpleHTTPRequestHandler):
    def list_directory(self, path):
        self.send_error(403, "directory listing disabled"); return None
    def translate_path(self, path):
        rel = pathlib.Path(path.split("?")[0].lstrip("/"))
        if any(part.startswith(".") for part in rel.parts):
            return "/nonexistent-dotfile"
        target = (root / rel).resolve()
        if root not in target.parents and target != root:
            return "/nonexistent-escape"
        return str(target)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
PY
