#!/usr/bin/env python3
"""Render an ARC (arc-analyse-go) model JSON as a standalone C4-style HTML page.

Usage: arc-render.py <arc-model.json> [--out FILE]
Model from: (cd arc-viewer backend && go run ./cmd/arc-analyse-go --infer --allow-errors <module>)
Layout heuristics: cmd/* boundaries are containers; components join the
container whose relationships reach them (runneragent/shell -> runner,
everything else -> serve); SQL boundaries render as datastores.
Standalone HTML, no CDN. Click nodes for relationships + call sites.
"""
import html
import json
import pathlib
import sys

CSS = """
 body{font-family:system-ui,sans-serif;margin:0;background:#0b0e13;color:#e6edf3}
 header{padding:12px 18px;border-bottom:1px solid #263041}
 header h1{font-size:17px;margin:0} .dim{color:#8b98a9;font-size:13px}
 main{display:flex;height:calc(100vh - 57px)}
 #graph{flex:1;overflow:auto}
 aside{width:370px;border-left:1px solid #263041;padding:16px;overflow:auto;background:#0d1219}
 aside h2{margin-top:0;font-size:16px;word-break:break-all}
 aside pre{white-space:pre-wrap;background:#161b22;padding:10px;border-radius:8px;font-size:12.5px}
 svg text{fill:#e6edf3;font-size:13px}
 .syslabel{fill:#8b98a9}
 .container{fill:#11161f;stroke:#58a6ff;stroke-width:1.6;cursor:pointer}
 .ctitle{font-size:18px;font-weight:700}.csub{fill:#8b98a9;font-size:12px}
 .chip{cursor:pointer}.chip rect{fill:#151c28;stroke:#3d4b63}
 .chip:hover rect{stroke:#58a6ff}.chip.sel rect{stroke:#7ee787;stroke-width:2}
 .datastore{fill:#121a26;stroke:#58a6ff;stroke-dasharray:5 4;cursor:pointer}
 .chiptitle{font-size:14px;font-weight:600}.chipsub{fill:#8b98a9;font-size:11.5px}
 .edge{stroke:#8b98a9;fill:none;marker-end:url(#arr)}
 .edge-label{fill:#8b98a9;font-size:11px}
 .warn{fill:#e3a008;font-size:12.5px}
"""

JS = r"""
const byId = {}; DATA.boundaries.forEach(b => byId[b.id] = b);
function esc(s){return (s||"").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));}
function show(id){
  const b = byId[id]; if (!b) return;
  document.querySelectorAll(".sel").forEach(n=>n.classList.remove("sel"));
  document.querySelectorAll(`[data-id="${CSS.escape(id)}"]`).forEach(n=>n.classList.add("sel"));
  const rel = DATA.relationships.filter(r => r.from === id || r.to === id);
  const lines = rel.map(r => {
    const dir = r.from === id ? "→" : "←";
    const cs = (r.callSites||[]).map(c=>`${c.file}:${c.line} ${c.symbol}`).join("\n  ");
    return `${dir} ${r.from === id ? r.to : r.from} [${r.label||r.type}]${r.declared ? " (declared)" : ""}\n  ${cs}`;
  }).join("\n") || "—";
  document.getElementById("panel").innerHTML =
    `<div class="kind">${esc(b.kind||"")} · ${esc(id)}</div><h2>${esc(b.name||id)}</h2>` +
    `<pre>${esc(JSON.stringify(b.ports||{}, null, 1))}</pre><h3>Relationships</h3><pre>${esc(lines)}</pre>`;
}
document.querySelectorAll("[data-id]").forEach(n => n.addEventListener("click", () => show(n.getAttribute("data-id"))));
"""

def main(argv):
    model_path = pathlib.Path(argv[1])
    out = pathlib.Path(argv[argv.index("--out") + 1]) if "--out" in argv else model_path.with_suffix(".html")
    data = json.loads(model_path.read_text())
    system = data["systems"][0]
    boundaries = system["boundaries"]
    containers = [b for b in boundaries if b.get("kind") == "container"]
    datastores = [b for b in boundaries if b.get("kind") == "datastore"]
    components = [b for b in boundaries if b.get("kind") == "component"]
    def short(bid):
        return bid.split(".")[-1]
    def assign(comp):
        return "runner" if any(k in comp["id"] for k in ("runneragent", "shell")) else "serve"
    W, H = 1240, 900
    parts = [f'<svg viewBox="0 0 {W} {H}" width="100%">']
    parts.append('<defs><marker id="arr" markerWidth="9" markerHeight="9" refX="8" refY="3.5" orient="auto"><path d="M0,0 L8,3.5 L0,7" fill="#8b98a9"/></marker></defs>')
    parts.append(f'<rect x="90" y="24" width="1060" height="640" rx="18" fill="none" stroke="#3d4b63" stroke-dasharray="7 6"/>')
    parts.append(f'<text x="116" y="52" class="syslabel">system · {html.escape(system.get("name", system["id"]))} (ARC model)</text>')
    cont_rect = {}
    for idx, cont in enumerate(containers[:2]):
        x, y = (120, 70) if idx == 0 else (660, 70)
        w, h = 520, 330
        cont_rect[cont["id"]] = (x, y, x + w, y + h)
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" class="container" data-id="{html.escape(cont["id"])}"/>')
        parts.append(f'<text x="{x+18}" y="{y+32}" class="ctitle">{html.escape(short(cont["id"]))}</text>')
        parts.append(f'<text x="{x+18}" y="{y+54}" class="csub">container · {html.escape(cont["id"])}</text>')
        mine = [c for c in components if assign(c) == ("serve" if idx == 0 else "runner")]
        for i, cp in enumerate(mine):
            cx = x + 18 + (i % 2) * 240
            cy = y + 72 + (i // 2) * 92
            parts.append(f'<g class="chip" data-id="{html.escape(cp["id"])}"><rect x="{cx}" y="{cy}" width="222" height="78" rx="10"/>'
                         f'<text x="{cx+12}" y="{cy+32}" class="chiptitle">{html.escape(cp.get("name") or short(cp["id"]))}</text>'
                         f'<text x="{cx+12}" y="{cy+56}" class="chipsub">component · {html.escape(short(cp["id"]))}</text></g>')
            cont_rect[cp["id"]] = (cx, cy, cx + 222, cy + 78)
    for i, ds in enumerate(datastores):
        dx, dy = 170 + i * 330, 470
        cont_rect[ds["id"]] = (dx, dy, dx + 290, dy + 96)
        parts.append(f'<g class="chip" data-id="{html.escape(ds["id"])}"><rect x="{dx}" y="{dy}" width="290" height="96" rx="12" class="datastore"/>'
                     f'<text x="{dx+14}" y="{dy+36}" class="chiptitle">{html.escape(ds.get("name") or short(ds["id"]))}</text>'
                     f'<text x="{dx+14}" y="{dy+62}" class="chipsub">datastore · {html.escape(ds["id"])}</text></g>')
    def center(bid):
        x1, y1, x2, y2 = cont_rect[bid]
        return (x1 + x2) / 2, (y1 + y2) / 2, (x2 - x1), (y2 - y1)
    for r in data.get("relationships", []):
        if r["from"] not in cont_rect or r["to"] not in cont_rect:
            continue
        ax, ay, aw, ah = center(r["from"])
        bx, by, bw, bh = center(r["to"])
        horiz = abs(bx - ax) >= abs(by - ay)
        if horiz:
            sx, sy = (ax + aw/2, ay) if bx > ax else (ax - aw/2, ay)
            tx, ty = (bx - bw/2, by) if bx > ax else (bx + bw/2, by)
            mx = (sx + tx) / 2
            d = f"M{sx},{sy} C {mx},{sy} {mx},{ty} {tx},{ty}"
        else:
            sx, sy = (ax, ay + ah/2) if by > ay else (ax, ay - ah/2)
            tx, ty = (bx, by - bh/2) if by > ay else (bx, by + bh/2)
            my = (sy + ty) / 2
            d = f"M{sx},{sy} C {sx},{my} {tx},{my} {tx},{ty}"
        parts.append(f'<path d="{d}" class="edge"/>')
        parts.append(f'<text x="{(sx+tx)/2}" y="{(sy+ty)/2 - 4}" class="edge-label" text-anchor="middle">{html.escape(r.get("label") or r.get("type",""))}</text>')
    warns = [f for f in data.get("findings", []) if f.get("severity") == "warning"]
    if warns:
        parts.append(f'<text x="116" y="560" class="warn">⚠ {len(warns)} ARC finding(s) — inferred boundaries; see panel after clicking a node</text>')
    parts.append("</svg>")
    svg = "\n".join(parts)
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Cache-Control" content="no-cache">
<title>Architecture (ARC) — {html.escape(system.get("name", system["id"]))}</title>
<style>{CSS}</style></head><body>
<header><h1>Architecture — {html.escape(system.get("name", system["id"]))} <span class="dim">(ARC model · {len(data.get("relationships",[]))} relationships · {len(data.get("findings",[]))} findings)</span></h1></header>
<main><div style="flex:1;overflow:auto">{svg}</div>
<aside id="panel"><p style="color:#8b98a9">Click a container, component or datastore…</p></aside></main>
<script>const DATA = {json.dumps(data)};</script>
<script>{JS}</script>
</body></html>
"""
    out.write_text(page)
    print(f"ARC HTML -> {out} ({len(containers)} containers, {len(datastores)} datastores, {len(data.get('relationships', []))} relationships)")

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
