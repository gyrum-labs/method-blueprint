#!/usr/bin/env python3
"""Generate a standalone C4-container-style architecture GUI for a Go module.

Derived from code via arch-extract.py --json-out: cmd/* binaries become
draggable containers, transitive imports become component chips,
sqlite-style packages become datastores, githubchecks/warpfindings
become externals, routes become labelled edges (redrawn live while
dragging). Standalone HTML (inline CSS/JS, no CDN); click for detail
panel, drag containers/blocks/datastores/externals to rearrange.

Usage: arch-gui.py <module-root> [--out FILE] (default: <module>/arch-gui.html)
"""
import html
import json
import pathlib
import subprocess
import sys
import tempfile

CSS = """
 body{font-family:system-ui,sans-serif;margin:0;background:#0b0e13;color:#e6edf3}
 header{padding:12px 18px;display:flex;gap:16px;align-items:center;border-bottom:1px solid #263041}
 header h1{font-size:17px;margin:0} .dim{color:#8b98a9;font-size:13px}
 input{background:#161b22;color:#e6edf3;border:1px solid #30363d;border-radius:6px;padding:6px 10px}
 main{display:flex;height:calc(100vh - 57px)}
 #canvaswrap{flex:1;overflow:auto}
 #canvas{position:relative;width:1240px;height:1120px;margin:12px;background-image:radial-gradient(#1c2839 1.1px, transparent 1.1px);background-size:26px 26px}
 .legend{position:absolute;left:130px;top:1040px;color:#8b98a9;font-size:12.5px}
 .legend b{color:#e6edf3}
 .sw{display:inline-block;width:12px;height:10px;border-radius:3px;margin:0 5px 0 14px;vertical-align:-1px}
 #edges{position:absolute;inset:0;width:1240px;height:880px;pointer-events:none}
 .boundary{position:absolute;border:1.5px dashed #3d4b63;border-radius:18px;pointer-events:none}
 .boundary span{position:absolute;top:10px;left:16px;color:#8b98a9;font-size:13px}
 .container{position:absolute;background:linear-gradient(180deg,#16202f,#0f141d);border:1.6px solid #58a6ff;border-radius:14px;padding:14px;cursor:grab;user-select:none;box-shadow:0 6px 24px rgba(0,0,0,.45)}
 .container.sel{border-color:#7ee787}
 .ctitle{font-size:18px;font-weight:700}.csub{color:#8b98a9;font-size:12px}
 .chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}
 .chip{background:linear-gradient(180deg,#1a2436,#121926);border:1px solid #46586f;border-radius:12px;padding:12px 14px;width:205px;cursor:grab;user-select:none;box-shadow:0 3px 10px rgba(0,0,0,.4)}
 .chip.sel{border-color:#7ee787;border-width:2px}
 .chiptitle{font-size:14px;font-weight:600}.chipsub{color:#8b98a9;font-size:11.5px}
 .warn{color:#0f141d;background:#e3a008;border-radius:999px;padding:3px 10px;font-size:12px;font-weight:700;margin-top:10px;display:inline-block}
 .qstate{position:absolute;width:190px;height:52px;background:#182233;border:1.6px solid #7ee787;border-radius:12px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:14px}
 .qlabel{position:absolute;color:#8b98a9;font-size:11.5px;white-space:nowrap}
 .qlabel.dashed{color:#e3a008}
 .resize-handle{position:absolute;right:6px;bottom:6px;width:0;height:0;border-style:solid;border-width:0 0 15px 15px;border-color:transparent transparent #58a6ff transparent;cursor:nwse-resize;opacity:.75;z-index:20}
 .syscont{position:absolute;background:linear-gradient(180deg,#141e2e,#0d1219);border:1.6px solid #58a6ff;border-radius:16px;padding:14px;cursor:grab;user-select:none;box-shadow:0 8px 28px rgba(0,0,0,.5)}
 .syscont .ctitle{font-size:17px;font-weight:700}.syscont .csub{color:#8b98a9;font-size:12px}
 .sysbox{position:absolute;cursor:grab;background:linear-gradient(180deg,#16202f,#0f141d);border:1.6px solid #58a6ff;border-radius:14px;padding:14px;cursor:grab;user-select:none;box-shadow:0 6px 24px rgba(0,0,0,.45)}
 .sysbox.zoomable{border-color:#7ee787}
 .sysbox .zbadge{color:#7ee787;font-size:11px}
 .sysbox.sel{border-color:#e3a008}
 .zoombox{position:absolute;background:#151c28;border:1px solid #46586f;border-radius:12px;padding:12px 14px;cursor:pointer;user-select:none}
 .zoombox:hover{border-color:#58a6ff}
 .crumb{background:#161b22;color:#e6edf3;border:1px solid #30363d;border-radius:8px;padding:6px 12px;cursor:pointer;margin:0 18px 8px}
 .type-domain{border-color:#2ea043!important;background:linear-gradient(180deg,#12251b,#0d1712)!important}
 .type-db{background:linear-gradient(180deg,#2a2148,#17132a)!important;border-color:#8957e5!important}
 .type-db::before{content:"DB ";color:#b392f0;font-weight:800}
 .external .chiptitle::before{content:"ext ";color:#8b98a9}
 .syscont .ctitle::before{content:"";}
 .datastore{position:absolute;background:#121a26;border:1.5px dashed #58a6ff;border-radius:14px;padding:14px 16px;cursor:grab;user-select:none}
 .external{position:absolute;background:#0d1219;border:1.5px dashed #3d4b63;border-radius:14px;padding:14px 16px;cursor:grab;user-select:none}
 #sysedges{z-index:6}
 .edge{stroke:#8b98a9;fill:none;marker-end:url(#arr)}
 .edge-label{fill:#c9d4e3;font-size:11.5px;paint-order:stroke;stroke:#0b0e13;stroke-width:4px;stroke-linejoin:round}
 aside{width:370px;border-left:1px solid #263041;padding:16px;overflow:auto;background:#0d1219}
 aside h2{margin-top:0;font-size:16px;word-break:break-all}
 aside pre{white-space:pre-wrap;background:#161b22;padding:10px;border-radius:8px;font-size:12.5px}
 .kind{color:#7ee787;font-size:12px;text-transform:uppercase;letter-spacing:.06em}
 .hint{color:#8b98a9;font-size:12px;padding:0 18px 8px}
 .tabs{display:flex;gap:8px} .tabbtn{background:#161b22;color:#8b98a9;border:1px solid #30363d;border-radius:8px;padding:6px 14px;cursor:pointer}
 .tabbtn.active{color:#e6edf3;border-color:#58a6ff;background:#1c2534}
 .tabview{display:none;flex:1;overflow:auto} .tabview.active{display:block}
 #view-structure #canvaswrap{height:100%}
 .lifecycle{padding:18px;max-width:1100px}
 .lifecycle h2{margin:4px 0 8px}
 .stepcard{display:flex;gap:14px;align-items:baseline;background:#11161f;border:1px solid #263041;border-radius:10px;padding:12px 16px;margin:10px 0}
 .stepactor{color:#7ee787;font-size:12px;min-width:210px}
"""

JS = r"""
const byPath = {}; DATA.packages.forEach(p => byPath[p.path] = p);
function esc(s){return (s||"").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));}
function show(path){
  const p = byPath[path];
  document.querySelectorAll(".sel").forEach(n=>n.classList.remove("sel"));
  const el = document.querySelector(`[data-id="${CSS.escape(path)}"]`);
  if (el) el.classList.add("sel");
  if (!p) { document.getElementById("panel").innerHTML = `<div class="kind">${esc(path)}</div><p>Container — click a component inside for detail.</p>`; return; }
  const inbound = DATA.packages.filter(q=>(q.imports||[]).includes(path)).map(q=>q.path);
  const routes = (p.routes||[]).map(r=>r.method+" "+r.path).join("\n") || "—";
  document.getElementById("panel").innerHTML =
    `<div class="kind">${esc(p.path)}</div><h2>${esc(p.short)}</h2>` +
    `<pre>${esc(p.doc || "(no package comment)")}</pre>` +
    `<h3>Routes</h3><pre>${esc(routes)}</pre>` +
    `<h3>API surface (exported funcs)</h3><pre>${esc((p.functions||[]).map(f=>f.name+" — "+(f.doc||"(undocumented)").slice(0,140)).join("\n")||"—")}</pre>` +
    `<h3>Imports</h3><pre>${esc((p.imports||[]).join("\n")||"—")}</pre>` +
    `<h3>Imported by</h3><pre>${esc(inbound.join("\n")||"—")}</pre>`;
}
function anchor(el, side){
  const r = el.getBoundingClientRect(), c = document.getElementById("canvaswrap").getBoundingClientRect();
  const x = r.left - c.left + document.getElementById("canvaswrap").scrollLeft;
  const y = r.top - c.top + document.getElementById("canvaswrap").scrollTop;
  if (side === "r") return [x + r.width, y + r.height/2];
  if (side === "l") return [x, y + r.height/2];
  if (side === "b") return [x + r.width/2, y + r.height];
  return [x + r.width/2, y];
}
function drawEdges(){
  const svg = document.getElementById("edges");
  svg.querySelectorAll(".edge,.edge-label").forEach(n=>n.remove());
  EDGES.forEach(e => {
    const a = document.querySelector(`[data-id="${CSS.escape(e.from)}"]`);
    const b = document.querySelector(`[data-id="${CSS.escape(e.to)}"]`);
    if (!a || !b) return;
    const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
    const ac = [ra.left+ra.width/2, ra.top+ra.height/2], bc = [rb.left+rb.width/2, rb.top+rb.height/2];
    const horiz = Math.abs(bc[0]-ac[0]) >= Math.abs(bc[1]-ac[1]);
    const sa = horiz ? (bc[0] > ac[0] ? "r" : "l") : (bc[1] > ac[1] ? "b" : "t");
    const sb = horiz ? (bc[0] > ac[0] ? "l" : "r") : (bc[1] > ac[1] ? "t" : "b");
    const p = anchor(a, sa), q = anchor(b, sb);
    const path = document.createElementNS("http://www.w3.org/2000/svg","path");
    path.setAttribute("class","edge");
    const mx = (p[0]+q[0])/2;
    if (e.to.startsWith("ext:")) {
      path.setAttribute("d", `M${p[0]-60},${p[1]} L${p[0]-60},${q[1]-18} L${q[0]},${q[1]-18} L${q[0]},${q[1]}`);
    } else {
      path.setAttribute("d", horiz ? `M${p[0]},${p[1]} L${mx},${p[1]} L${mx},${q[1]} L${q[0]},${q[1]}`
                                   : `M${p[0]},${p[1]} L${p[0]},${(p[1]+q[1])/2} L${q[0]},${(p[1]+q[1])/2} L${q[0]},${q[1]}`);
    }
    svg.appendChild(path);
    const t = document.createElementNS("http://www.w3.org/2000/svg","text");
    t.setAttribute("class","edge-label"); t.setAttribute("x",(p[0]+q[0])/2); t.setAttribute("y",(p[1]+q[1])/2 - 4);
    t.setAttribute("text-anchor","middle"); t.textContent = e.label;
    svg.appendChild(t);
  });
}
function makeDraggable(el){
  let sx = null, sy = 0, ox0 = 0, oy0 = 0, moved = false;
  el.addEventListener("pointerdown", e => {
    if ((el.classList.contains("container") || el.classList.contains("syscont")) && e.target.closest(".chip,.zoombox")) return;
    sx = e.clientX; sy = e.clientY; moved = false;
    ox0 = parseFloat(el.dataset.tx || 0); oy0 = parseFloat(el.dataset.ty || 0);
    el.style.zIndex = 10;
    el.setPointerCapture(e.pointerId);
  });
  el.addEventListener("pointermove", e => {
    if (sx == null) return;
    const dx = e.clientX - sx, dy = e.clientY - sy;
    if (Math.abs(dx) + Math.abs(dy) > 3) moved = true;
    if (moved) {
      let nx = ox0 + dx, ny = oy0 + dy;
      el.style.transform = `translate(${nx}px,${ny}px)`;
      // Containment: chips/zoomboxes stay inside their container; containers move freely.
      const holder = (el.classList.contains("chip") || el.classList.contains("zoombox"))
        ? el.parentElement.closest(".container,.syscont") : null;
      if (holder) {
        const pr = holder.getBoundingClientRect(), r = el.getBoundingClientRect();
        let cx = 0, cy = 0;
        if (r.left < pr.left) cx = pr.left - r.left; else if (r.right > pr.right) cx = pr.right - r.right;
        if (r.top < pr.top) cy = pr.top - r.top; else if (r.bottom > pr.bottom) cy = pr.bottom - r.bottom;
        if (cx || cy) { nx += cx; ny += cy; el.style.transform = `translate(${nx}px,${ny}px)`; }
      }
      el.dataset.tx = nx; el.dataset.ty = ny;
      drawEdges(); if (typeof drawSysEdges === 'function') drawSysEdges();
    }
  });
  el.addEventListener("pointerup", () => {
    if (!moved && sx != null) {
      if (el.dataset.zoom) renderZoom(el.dataset.zoom);
      else show(el.getAttribute("data-id"));
    }
    sx = null;
  });
}
function addResizeHandles(scope){
  scope.querySelectorAll(".container,.syscont").forEach(el => {
    if (el.dataset.rbound) return;
    el.dataset.rbound = "1";
    const h = document.createElement("div");
    h.className = "resize-handle"; h.title = "Drag to resize container";
    el.appendChild(h);
    h.addEventListener("pointerdown", e => {
      e.stopPropagation(); e.preventDefault();
      const sx = e.clientX, sy = e.clientY, w0 = el.offsetWidth, h0 = el.offsetHeight;
      const mv = ev => {
        el.style.width = Math.max(240, w0 + ev.clientX - sx) + "px";
        el.style.height = Math.max(150, h0 + ev.clientY - sy) + "px";
        drawEdges(); if (typeof drawSysEdges === "function") drawSysEdges();
      };
      const up = () => { window.removeEventListener("pointermove", mv); window.removeEventListener("pointerup", up); };
      window.addEventListener("pointermove", mv); window.addEventListener("pointerup", up);
    });
  });
}
function bindDraggables(scope){
  scope.querySelectorAll(".container,.chip,.datastore,.external,.sysbox,.zoombox,.syscont").forEach(el => {
    if (!el.dataset.bound) { el.dataset.bound = "1"; makeDraggable(el); }
  });
  addResizeHandles(scope);
}
bindDraggables(document);
document.getElementById("q").addEventListener("input", e => {
  const q = e.target.value.toLowerCase();
  document.querySelectorAll("[data-id]").forEach(n => {
    const p = byPath[n.getAttribute("data-id")];
    const hit = !q || !p || p.path.toLowerCase().includes(q) || (p.doc||"").toLowerCase().includes(q);
    n.style.opacity = hit ? "" : ".25";
  });
});
document.getElementById("stats").textContent = DATA.packages.length + " packages · " + DATA.packages.reduce((a,p)=>a+p.route_count,0) + " routes — drag blocks/containers to rearrange";
let SYS_CUR = null;
function drawSysEdges(){
  const svg = document.getElementById("sysedges"); if (!svg || !SYS_CUR) return;
  svg.querySelectorAll(".edge,.edge-label").forEach(n=>n.remove());
  const host = document.getElementById("syscanvas");
  const sc = document.getElementById("view-system");
  const cr = host.getBoundingClientRect();
  const box = id => host.querySelector(`[data-id="${CSS.escape(id)}"]`);
  const pt = (el, side) => {
    const r = el.getBoundingClientRect();
    const x = r.left - cr.left + sc.scrollLeft, y = r.top - cr.top + sc.scrollTop;
    if (side === "r") return [x + r.width, y + r.height/2];
    if (side === "l") return [x, y + r.height/2];
    if (side === "b") return [x + r.width/2, y + r.height];
    return [x + r.width/2, y];
  };
  (SYS_CUR.edges||[]).forEach(e => {
    const a = box(e.from), b = box(e.to); if (!a || !b) return;
    const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
    const horiz = Math.abs((rb.left+rb.width/2)-(ra.left+ra.width/2)) >= Math.abs((rb.top+rb.height/2)-(ra.top+ra.height/2));
    const p1 = pt(a, horiz ? (rb.left > ra.left ? "r" : "l") : (rb.top > ra.top ? "b" : "t"));
    const p2 = pt(b, horiz ? (rb.left > ra.left ? "l" : "r") : (rb.top > ra.top ? "t" : "b"));
    const mx = (p1[0]+p2[0])/2;
    const path = document.createElementNS("http://www.w3.org/2000/svg","path");
    path.setAttribute("class","edge"); path.setAttribute("marker-end","url(#arr2)");
    path.setAttribute("d", horiz ? `M${p1[0]},${p1[1]} L${mx},${p1[1]} L${mx},${p2[1]} L${p2[0]},${p2[1]}`
                                 : `M${p1[0]},${p1[1]} L${p1[0]},${(p1[1]+p2[1])/2} L${p2[0]},${(p1[1]+p2[1])/2} L${p2[0]},${p2[1]}`);
    svg.appendChild(path);
    const t = document.createElementNS("http://www.w3.org/2000/svg","text");
    t.setAttribute("class","edge-label"); t.setAttribute("x", mx); t.setAttribute("y", (p1[1]+p2[1])/2 - 4);
    t.setAttribute("text-anchor","middle"); t.textContent = e.label;
    svg.appendChild(t);
  });
}
function renderZoom(name){
  const host = document.getElementById("syscanvas");
  const v = VIEWS[name]; if (!v) return renderSystem();
  host.innerHTML = `<button class="crumb" id="backbtn">← System</button><h2 style="margin:0 18px 6px">${esc(v.title)}</h2>` +
    ((v.body) ? `<p class="dim" style="margin:0 18px 10px">${esc(v.body)}</p>` : "");
  (v.boxes||[]).forEach(b => {
    const d = document.createElement("div");
    d.className = "zoombox" + (b.id.includes("domain") ? " type-domain" : b.id.includes("sqlite") ? " type-db" : ""); d.dataset.id = b.id;
    d.style.cssText = `left:${b.x}px;top:${b.y}px;width:${b.w}px;min-height:${b.h}px;position:absolute`;
    d.innerHTML = `<div class="chiptitle">${esc(b.title)}</div><div class="chipsub">${esc(b.sub||"")}</div>`;
    host.appendChild(d);
  });
  SYS_CUR = v; bindDraggables(host);
  document.getElementById("backbtn").addEventListener("click", renderSystem);
}
function renderSystem(){
  const host = document.getElementById("syscanvas");
  const v = VIEWS.system;
  host.innerHTML = '<div class="boundary" style="left:90px;top:20px;width:1060px;height:560px"><span>system · warp-queue system (loopback pilot) — click container to zoom, drag to rearrange</span></div>' +
    '<svg id="sysedges" style="position:absolute;inset:0;width:1240px;height:880px;pointer-events:none"><defs><marker id="arr2" markerWidth="9" markerHeight="9" refX="8" refY="3.5" orient="auto"><path d="M0,0 L8,3.5 L0,7" fill="#8b98a9"/></marker></defs></svg>';
  (v.containers||[]).forEach(c => {
    const cd = document.createElement("div");
    cd.className = "syscont"; cd.dataset.id = c.id; cd.dataset.zoom = c.zoom || "";
    cd.style.cssText = `left:${c.x}px;top:${c.y}px;width:${c.w}px;height:${c.h}px`;
    cd.innerHTML = `<div class="ctitle">${esc(c.title)}${c.zoom ? ' <span class="zbadge">zoom ⤢</span>' : ""}</div><div class="csub">${esc(c.sub||"")}</div>`;
    (c.children||[]).forEach(ch => {
      const d = document.createElement("div");
      d.className = "zoombox" + (ch.id.includes("domain") ? " type-domain" : ch.id.includes("sqlite") ? " type-db" : ""); d.dataset.id = ch.id;
      d.style.cssText = `left:${ch.x}px;top:${ch.y}px;width:${ch.w}px;min-height:${ch.h}px`;
      d.innerHTML = `<div class="chiptitle">${esc(ch.title)}</div><div class="chipsub">${esc(ch.sub||"")}</div>`;
      cd.appendChild(d);
    });
    host.appendChild(cd);
  });
  (v.externals||[]).forEach(b => {
    const d = document.createElement("div");
    d.className = "sysbox external"; d.dataset.id = b.id;
    d.style.cssText = `left:${b.x}px;top:${b.y}px;width:${b.w}px;min-height:${b.h}px;border-style:dashed`;
    d.innerHTML = `<div class="ctitle" style="font-size:16px">${esc(b.title)}</div><div class="csub">${esc(b.sub||"")}</div>`;
    host.appendChild(d);
  });
  SYS_CUR = v; bindDraggables(host);
  requestAnimationFrame(drawSysEdges);
}
renderSystem();
document.querySelectorAll(".tabbtn").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll(".tabbtn").forEach(x => x.classList.toggle("active", x === b));
  document.querySelectorAll(".tabview").forEach(v => v.classList.toggle("active", v.id === "view-" + b.dataset.view));
  if (b.dataset.view === "structure") drawEdges();
}));
drawEdges();
window.addEventListener("resize", drawEdges);
"""

def python_model(root):
    """Fallback extractor for Python modules (same JSON shape as arch-extract)."""
    import ast
    import re as _re
    py_files = [f for f in root.rglob("*.py") if "test" not in f.name and "__pycache__" not in f.parts and f.stem != "__init__"]
    entry_stems = {"main", "server", "app", "__main__"}
    packages = []
    for f in py_files:
        rel = f.relative_to(root)
        stem = f.stem
        is_entry = stem in entry_stems
        path = f"cmd/{stem}" if is_entry else str(rel.with_suffix(""))
        text = f.read_text(errors="replace")
        doc, imports, routes = "", set(), []
        try:
            mod = ast.parse(text)
            if (d := ast.get_docstring(mod)):
                doc = " ".join(d.split())
            for node in ast.walk(mod):
                if isinstance(node, ast.Import):
                    for a in node.names:
                        imports.add(a.name)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    imports.add(node.module)
        except SyntaxError:
            pass
        for _obj, meth, pth in _re.findall(r'@(\w+)\.(get|post|put|delete|patch|route)\("([^"]+)"', text):
            routes.append({"method": meth.upper() if meth != "route" else "GET", "path": pth})
        packages.append({"path": path, "short": stem, "doc": doc, "imports": [],
                         "routes": routes, "route_count": len(routes), "_raw": sorted(imports)})
    def resolve(imp):
        parts = imp.split(".")
        for n in range(len(parts), 0, -1):
            cand = "/".join(parts[:n])
            for pkg in packages:
                if pkg["path"] == cand or pkg["path"].endswith("/" + cand) or pkg["short"] == parts[-1]:
                    return pkg["path"]
        return None
    for pkg in packages:
        pkg["imports"] = sorted({r for r in (resolve(i) for i in pkg.pop("_raw")) if r and r != pkg["path"]})
    reachable = set()
    stack = [pkg["path"] for pkg in packages if pkg["path"].startswith("cmd/")]
    by_path = {pkg["path"]: pkg for pkg in packages}
    while stack:
        cur = stack.pop()
        if cur in reachable or cur not in by_path:
            continue
        reachable.add(cur)
        stack.extend(by_path[cur]["imports"])
    unassigned = [pkg["path"] for pkg in packages if pkg["path"] not in reachable]
    if unassigned:
        packages.append({"path": "cmd/app", "short": "app", "doc": "Application modules (unassigned)",
                         "imports": unassigned, "routes": [], "route_count": 0})
    return {"module": root.name, "packages": packages}


def build_model(data):
    pkgs = {p["path"]: p for p in data["packages"]}
    cmds = [p for p in data["packages"] if p["path"].startswith("cmd/")]
    def reach(start):
        seen, stack = set(), [start]
        while stack:
            cur = stack.pop()
            if cur in seen or cur not in pkgs:
                continue
            seen.add(cur)
            stack.extend(pkgs[cur]["imports"])
        return seen
    containers = [{"pkg": c, "members": sorted(reach(c["path"]) - {c["path"]})} for c in cmds]
    containers.sort(key=lambda c: 0 if any(m.endswith("httpapi") for m in c["members"]) else 1)
    return pkgs, containers

def kind_of(path):
    if "/adapters/" in path:
        return "adapter"
    if path.startswith("cmd/"):
        return "entrypoint"
    if "domain" in path:
        return "domain core"
    return path.split("/")[-1]

def render(root, data):
    pkgs, containers = build_model(data)
    cfg = data.get("_cfg", {})
    ds_names = tuple(cfg.get("datastores", ["sqlite", "postgres", "mysql", "db"]))
    ext_names = tuple(cfg.get("externals", {}).keys()) or ("githubchecks", "warpfindings", "httpclient")
    is_ds = lambda p: any(p["short"] == n for n in ds_names)
    is_ext = lambda p: any(p["short"] == n for n in ext_names)
    html_parts = ['<div id="canvas">']
    html_parts.append('<svg id="edges" width="1240" height="1120"><defs><marker id="arr" markerWidth="9" markerHeight="9" refX="8" refY="3.5" orient="auto"><path d="M0,0 L8,3.5 L0,7" fill="#8b98a9"/></marker></defs></svg>')
    html_parts.append(f'<div class="boundary" style="left:90px;top:20px;width:1060px;height:640px"><span>system · {html.escape(data.get('module', root.name))}</span></div>')
    edges = []
    positions = [(120, 60), (660, 60)]
    cont_ids = []
    seen_members = set()
    _assigned_all = set()
    for _c in containers:
        _assigned_all |= set(_c["members"])
    _unwired = [pp for pp in data["packages"] if pp["path"] not in _assigned_all and not is_ds(pp) and not pp["path"].startswith("cmd/")]
    for idx, cont in enumerate(containers[:2]):
        cont["chips"] = [m for m in cont["members"] if m not in seen_members]
        seen_members.update(cont["members"])
        x, y = positions[idx]
        cid = "cont:" + cont["pkg"]["path"]
        cont_ids.append(cid)
        chips = [pkgs[m] for m in cont["chips"] if not is_ds(pkgs[m])]
        if idx == 0:
            chips = chips + [u for u in _unwired if u not in chips]
        chip_html = "".join(
            f'<div class="chip{" type-domain" if "domain" in cp["path"] else " type-db" if cp["short"]=="sqlite" else ""}" data-id="{html.escape(cp["path"])}"{" style=\"border-style:dashed\"" if cp in _unwired else ""}><div class="chiptitle">{html.escape(cp["short"])}{"" if cp["doc"] else " ⚠"}</div>'
            f'<div class="chipsub">{html.escape(kind_of(cp["path"]))} · {cp["route_count"]} routes{" · unwired (tested only)" if cp in _unwired else ""}</div>{"<div class=\"chipsub\" style=\"color:#d67ba8\">loopback only · bearer token</div>" if cp["short"]=="httpapi" else ""}</div>'
            for cp in chips)
        warns = [cp["short"] for cp in chips if not cp["doc"]]
        warn_html = f'<div class="warn">⚠ {len(warns)} undocumented: {html.escape(", ".join(warns))}</div>' if warns else ""
        rows = (len(chips) + 1) // 2
        cheight = 86 + rows * 98 + (26 if warns else 0)
        html_parts.append(
            f'<div class="container" data-id="{html.escape(cid)}" style="left:{x}px;top:{y}px;width:480px;height:{cheight}px">'
            f'<div class="ctitle">{html.escape(cont["pkg"]["short"])}</div>'
            f'<div class="csub">container · {html.escape(cont["pkg"]["path"])} — drag title area</div>'
            f'<div class="chips">{chip_html}</div>{warn_html}</div>')
    edges.append({"from": "intake", "to": "internal/adapters/httpapi", "label": "POST /events"})
    if len(containers) >= 2:
        edges.append({"from": cont_ids[1], "to": cont_ids[0], "label": "claim · progress · result"})  # runner -> serve
        shared = set(containers[1]["members"]) & set(containers[0]["members"])
        for m in sorted(shared):
            if not is_ds(pkgs[m]):
                edges.append({"from": cont_ids[1], "to": m, "label": "imports " + pkgs[m]["short"]})
    ds_list = [p for p in data["packages"] if is_ds(p)]
    for i, dp in enumerate(ds_list):
        dx, dy = 450, 470
        html_parts.append(f'<div class="datastore" data-id="{html.escape(dp["path"])}" style="left:{dx}px;top:{dy}px;width:340px">'
                          f'<div class="chiptitle">{html.escape(dp["short"].title())} database</div>'
                          f'<div class="chipsub">datastore · {html.escape(dp["path"])} — drag me</div></div>')
        if cont_ids:
            edges.append({"from": cont_ids[0], "to": dp["path"], "label": "jobs + events (WAL)"})  # serve -> datastore
    # --- lifecycle view (living-system flow, separate tab) ---
    q = data.get("_queue", {})
    qmethods = set(q.get("methods", []))
    qstates = q.get("states", ["queued", "claimed", "result-submitted", "published"])
    steps = []
    if "ClaimNext" in qmethods:
        steps.append(("Runner → Scheduler", "claim-next", "roster caps govern · slot + penalty checks · fence++ · 15m lease"))
    if "Progress" in qmethods or "Heartbeat" in qmethods:
        steps.append(("Runner → Scheduler", "heartbeat / progress", "heartbeat extends lease only · progress sets ProgressAt"))
    if "SubmitResult" in qmethods:
        steps.append(("Runner → Scheduler", "SubmitResult(passed)", "holder + fence + live lease required · claim ≠ verdict"))
    if "PendingPublish" in qmethods or "PublishPending" in qmethods:
        steps.append(("Scheduler → Publisher", "publish-pending", "scheduler actor only · adopt-by-external_id, never duplicate"))
    if "MarkPublished" in qmethods:
        steps.append(("Publisher → Scheduler → Store", "MarkPublished", "persist check_run_id · state=published (terminal)"))
    steps.append(("Scheduler", "lease expiry / timeout", "requeue fence++ · infra timeout penalises (kind, host)"))
    _lbls = ["Enqueue", "ClaimNext (fence+lease)", "SubmitResult"]
    state_html = ""
    for i, st in enumerate(qstates):
        state_html += f'<div class="qstate" style="left:{130+i*252}px;top:56px">{html.escape(st)}</div>'
        if i < len(_lbls):
            state_html += f'<div class="qlabel" style="left:{130+i*252+90}px;top:120px;width:250px;text-align:center">{html.escape(_lbls[i])} →</div>'
    steps_html = "".join(
        f'<div class="stepcard"><span class="stepactor">{html.escape(a)}</span><b>{html.escape(t)}</b><span class="dim">{html.escape(b)}</span></div>'
        for a, t, b in steps)
    feats = q.get("features", [])
    lifecycle_html = (
        '<div class="lifecycle"><h2>Living-system flow — one job journey</h2>'
        '<p class="dim">States: ' + " → ".join(html.escape(x) for x in qstates) + '</p>'
        f'<div style="position:relative;height:150px">{state_html}'
        '<div class="qlabel dashed" style="left:300px;top:132px">↺ lease expiry / timeout → requeue (fence++)</div></div>'
        + (f'<p class="dim">{" · ".join(html.escape(f) for f in feats)}</p>' if feats else "")
        + steps_html + "</div>")
    exts = [p for p in data["packages"] if is_ext(p)]
    ex = 130
    for ep in exts:
        _ext = cfg.get("externals", {})
        label = tuple(_ext[ep["short"]]) if ep["short"] in _ext else {"githubchecks": ("GitHub Checks API", "POST check-runs"), "warpfindings": ("Warp API", "GET /api/v1/findings")}.get(ep["short"], (ep["short"], "external"))
        html_parts.append(f'<div class="external" data-id="ext:{html.escape(ep["path"])}" style="left:{ex}px;top:920px;width:300px">'
                          f'<div class="chiptitle">{html.escape(label[0])}</div><div class="chipsub">external · {html.escape(ep["path"])}</div></div>')
        edges.append({"from": ep["path"], "to": "ext:" + ep["path"], "label": label[1]})
        ex += 360
    # intake caller (external actor) + legend, matching reference composition
    html_parts.append('<div class="external" data-id="intake" style="left:130px;top:760px;width:300px">'
                      '<div class="chiptitle">Intake caller</div><div class="chipsub">external · POST /events</div></div>')
    _nb = sum(1 for c in containers for m in c["members"] if not is_ds(pkgs[m]))
    _ndb = len([pp for pp in data["packages"] if is_ds(pp)])
    _next = len(exts) + 1
    html_parts.append('<div class="legend" style="top:1080px"><span class="sw" style="background:#16202f;border:1px solid #58a6ff"></span><b>_container_</b> ▣ &nbsp; <span class="sw" style="background:#151c28;border:1px solid #2ea043"></span>component/domain &nbsp; <span class="sw" style="background:#241a3d;border:1px solid #8957e5"></span>datastore &nbsp; <span class="sw" style="background:#0d1219;border:1px dashed #8b98a9"></span>external</div>')
    html_parts.append(f'<div class="legend"><b>Legend</b><span class="sw" style="background:#1d3a2a;border:1px solid #2ea043"></span>Backend {_nb}'
                      f'<span class="sw" style="background:#241a3d;border:1px solid #8957e5"></span>Database {_ndb}'
                      f'<span class="sw" style="background:#161b22;border:1px solid #8b98a9"></span>External {_next}</div>')
    html_parts.append("</div>")
    return "\n".join(html_parts), edges, lifecycle_html

def build_views(root, data):
    pkgs = {p["path"]: p for p in data["packages"]}
    def pkg(pth):
        return pkgs.get(pth, {})
    def doc1(pth):
        return (pkg(pth).get("doc") or "")[:110]
    # DB tables from sqlite adapter source
    tables = []
    for f in root.rglob("*.go"):
        if "sqlite" in f.parts:
            import re as _re
            for tname, body in _re.findall(r"CREATE TABLE IF NOT EXISTS (\w+) \((.*?)\)", f.read_text(errors="replace"), _re.S):
                cols = [ln.strip().split()[0].strip(",") for ln in body.splitlines()
                        if ln.strip() and not ln.strip().startswith(")")]
                tables.append({"id": "table:" + tname, "title": tname, "sub": ", ".join(cols[:8]), "detail": "\n".join(cols)})
    # endpoints for externals
    def endpoints(marker):
        eps = []
        for f in root.rglob("*.go"):
            if marker in f.parts:
                import re as _re
                for m in _re.findall(r'"([^"]*' + marker + r'[^"]*)"', f.read_text(errors="replace")):
                    if "/" in m and " " not in m:
                        eps.append(m)
        return sorted(set(eps))[:6]
    def boxes_for(paths, cols=2):
        out = []
        for i, pth in enumerate(paths):
            pp = pkg(pth)
            out.append({"id": pth, "title": pp.get("short", pth), "sub": doc1(pth) or kind_of(pth),
                        "x": 20 + (i % cols) * 330, "y": 90 + (i // cols) * 130, "w": 300, "h": 104})
        return out
    serve_members = [p["path"] for p in data["packages"] if "/adapters/" in p["path"] or "domain" in p["path"]]
    runner_members = [p["path"] for p in data["packages"] if "runneragent" in p["path"] or "shell" in p["path"]]
    q = data.get("_queue", {})
    qboxes = []
    for i, st in enumerate(q.get("states", [])):
        qboxes.append({"id": "state:" + st, "title": st, "sub": "domain state", "x": 20 + i * 250, "y": 90, "w": 220, "h": 80})
    return {
        "system": {
            "title": "System overview — click a container to zoom, drag to rearrange",
            "containers": [
                {"id": "cont:cmd/serve", "title": "Serve", "sub": "container · cmd/serve", "zoom": "serve", "x": 140, "y": 90, "w": 560, "h": 356,
                 "children": [
                     {"id": "internal/adapters/httpapi", "title": "HTTP API", "sub": "7 canonical routes · loopback only", "x": 18, "y": 66, "w": 238, "h": 84},
                     {"id": "internal/domain", "title": "Queue / Domain Scheduler", "sub": "fences · leases · penalties", "x": 302, "y": 66, "w": 238, "h": 84},
                     {"id": "internal/adapters/fake", "title": "Publisher (fake)", "sub": "opt-in · adopt-by-external_id", "x": 302, "y": 168, "w": 238, "h": 84},
                     {"id": "internal/adapters/warpfindings", "title": "Findings reader", "sub": "read-only stuck annotation", "x": 18, "y": 168, "w": 238, "h": 84},
                     {"id": "internal/adapters/sqlite", "title": "SQLite", "sub": "jobs + events · WAL", "x": 170, "y": 258, "w": 238, "h": 64},
                 ]},
                {"id": "cont:cmd/runner", "title": "Runner", "sub": "container · cmd/runner", "zoom": "runner", "x": 736, "y": 90, "w": 400, "h": 200,
                 "children": [
                     {"id": "cmd/runner", "title": "Runner", "sub": "enrolled helper", "x": 18, "y": 66, "w": 168, "h": 80},
                     {"id": "internal/adapters/shell", "title": "Shell executor", "sub": "allowlisted env · steps", "x": 198, "y": 66, "w": 168, "h": 80},
                 ]},
            ],
            "externals": [
                {"id": "intake", "title": "Intake caller", "sub": "external · POST /events", "x": 140, "y": 640, "w": 280, "h": 80},
                {"id": "ext:internal/adapters/warpfindings", "title": "Warp API", "sub": "external · GET /api/v1/findings", "x": 470, "y": 640, "w": 300, "h": 80},
                {"id": "ext:internal/adapters/githubchecks", "title": "GitHub Checks API", "sub": "external · POST check-runs", "x": 820, "y": 640, "w": 300, "h": 80},
            ],
            "edges": [
                {"from": "intake", "to": "internal/adapters/httpapi", "label": "POST /events"},
                {"from": "cmd/runner", "to": "internal/adapters/httpapi", "label": "claim · progress · result"},
                {"from": "cmd/runner", "to": "internal/adapters/shell", "label": "exec steps"},
                {"from": "internal/adapters/httpapi", "to": "internal/domain", "label": "calls"},
                {"from": "internal/domain", "to": "internal/adapters/fake", "label": "publish"},
                {"from": "internal/domain", "to": "internal/adapters/sqlite", "label": "journal"},
                {"from": "internal/adapters/httpapi", "to": "internal/adapters/warpfindings", "label": "stuck read-back"},
                {"from": "internal/adapters/warpfindings", "to": "ext:internal/adapters/warpfindings", "label": "GET /api/v1/findings"},
                {"from": "internal/adapters/fake", "to": "ext:internal/adapters/githubchecks", "label": "POST check-runs (pilot; unwired now)"},
            ],
        },
        "serve": {"title": "Serve container — components", "boxes": boxes_for(serve_members)},
        "runner": {"title": "Runner container — components", "boxes": boxes_for(runner_members)},
        "queue": {"title": "Queue — lifecycle states", "boxes": qboxes, "body": " ".join(q.get("features", []))},
        "db": {"title": "SQLite database — tables", "boxes": tables},
        "warpapi": {"title": "Warp API — findings", "boxes": [
            {"id": "ep:" + e, "title": e, "sub": "endpoint", "x": 20, "y": 90, "w": 420, "h": 80} for e in endpoints("findings")]},
        "github": {"title": "GitHub Checks API", "boxes": [
            {"id": "ep:" + e, "title": e, "sub": "endpoint", "x": 20, "y": 90, "w": 460, "h": 80} for e in endpoints("check-runs")]},
    }


def main(argv):
    root = pathlib.Path(argv[1]).resolve()
    out = root / "arch-gui.html"
    if "--out" in argv:
        out = pathlib.Path(argv[argv.index("--out") + 1])
    extract = pathlib.Path(__file__).resolve().parent / "arch-extract.py"
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
        tmp = tf.name
    if (root / "go.mod").exists():
        subprocess.run([sys.executable, str(extract), str(root), "--json-out", tmp], check=True)
        data = json.loads(pathlib.Path(tmp).read_text())
    else:
        data = python_model(root)
    if not any(p_["path"] == "intake" for p_ in data["packages"]):
        data["packages"].append({"path": "intake", "short": "Intake caller",
            "doc": "External caller: POST /events (202 new / 200 identical redelivery / 409 conflict). Client fields only; server assigns priority/state/fence.",
            "imports": [], "routes": [{"method": "POST", "path": "/events"}], "route_count": 1, "functions": []})
    # queue facts from domain sources (states + exported Scheduler methods)
    import re as _re
    dom_files = [f for f in root.rglob("*.go") if "domain" in f.parts and "_test.go" not in f.name]
    dom_text = "\n".join(f.read_text(errors="replace") for f in dom_files)
    states = _re.findall(r'State\w+\s+State\s*=\s*"([^"]+)"', dom_text)
    methods = sorted(set(_re.findall(r"func \(s \*Scheduler\) (\w+)", dom_text)))
    feats = []
    if "train-validation" in dom_text: feats.append("FR-3 slot \u22641 train-validation/repo")
    if "Timeout" in methods: feats.append("host penalties (1h\u219224h)")
    if "Roster" in methods or "SetRoster" in methods: feats.append("roster-attested caps")
    if "Audit" in methods: feats.append("audit journal + replay")
    if states: data["_queue"] = {"states": states, "methods": methods, "features": feats}
    # arch.json overrides: datastore names + external labels + system name
    cfg = {}
    if (root / "arch.json").exists():
        cfg = json.loads((root / "arch.json").read_text())
    data["_cfg"] = cfg
    views = build_views(root, data)
    canvas, edges, lifecycle = render(root, data)
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Cache-Control" content="no-cache"><title>Architecture — {html.escape(root.name)}</title>
<style>{CSS}</style></head><body>
<header><h1>Architecture — {html.escape(root.name)}</h1><span class="dim" id="stats"></span>
<nav class="tabs"><button class="tabbtn active" data-view="system">System (zoom)</button><button class="tabbtn" data-view="structure">Structure (code)</button><button class="tabbtn" data-view="lifecycle">Lifecycle (living flow)</button></nav>
<input id="q" type="search" placeholder="filter packages…"></header>
<div class="hint">Drag containers, blocks, datastore or externals with the pointer; click for details. Edges redraw live.</div>
<main><div id="view-system" class="tabview active"><div id="syscanvas" style="position:relative;width:1240px;height:880px;margin:12px"></div></div><div id="view-structure" class="tabview"><div id="canvaswrap">{canvas}</div></div><div id="view-lifecycle" class="tabview">{lifecycle}</div>
<aside id="panel"><p style="color:#8b98a9">Click a container or component…</p></aside></main>
<script>const DATA = {json.dumps(data)}; const EDGES = {json.dumps(edges)}; const VIEWS = {json.dumps(views)};</script>
<script>{JS}</script>
</body></html>
"""
    out.write_text(page)
    print(f"C4 arch GUI (draggable) -> {out} ({len(data['packages'])} packages)")

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
