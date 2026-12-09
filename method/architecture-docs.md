# Architectural docs — hybrid: hand-written why, extracted what

> Structure **v0.1**. Applies to every pack's `01-spec/architecture.md`.

## The proposal (answered: both, split by fact type)

| Fact kind | Source | Dies how |
|---|---|---|
| Structure (packages, deps, routes, schema) | **Extracted from code** (`method/arch-extract.py`) into marked GENERATED sections | Drift test: re-run + diff in gate; stale generation fails |
| Why / intent / trade-offs / five-year-old story | **Hand-written** narrative + `intent/` DECISIONS | Rot protected by persona review (Design Patterns) + MOD linkage |
| Contracts (routes/schemas) | Single route table in code → OpenAPI YAML (drift-tested) + §Interfaces prose | OpenAPI drift gate |

Pure hand-written architecture docs rot silently (impl-2's invented
routes are the cautionary tale). Pure generated docs can't say *why*
— that's `intent/`'s job. Pure code comments alone scatter the story.

## Specifying comment blocks (the extraction contract)

Package doc comments in Go are the extraction source — write them as:

```go
// Package domain holds scheduling rules ONLY: admission, fences,
// penalties, roster. No infrastructure imports (GR1).
// Invariants: fence monotonic per job; submit never publishes.
package domain
```

The extractor reads the first package-comment paragraph, internal imports
resolved against the Go module path, and routes from recognizable
registrations and route tables.

Visual GUI: `method/arch-gui.py <module>` renders a standalone
C4-container-style page from the same extraction — dashed system
boundary, containers (one per `cmd/` binary) with component chips,
datastore + external nodes, labelled route edges, ⚠ undocumented-
package warnings; click container/chip → doc/deps/routes panel;
filter box; no CDN. Generated artifact — regenerate on structural
change like the Markdown sections (impl-5: serve + runner containers,
SQLite datastore, GitHub/Warp externals). Everything else in architecture.md is
hand narrative linking to intent rows.

## Workflow

1. Seed by review (reverse-spec Mode A: read code, draft narrative).
2. Maintain by extraction: any structural change regenerates the
   GENERATED sections (`arch-extract.py <module> --out <file>`);
   narrative updated same-change when intent moves (MOD record).
3. Gate: smoke/CI re-runs extractor, diffs committed output — drift
   fails like OpenAPI drift. New packages without doc comments are
   flagged in generated output (`_(no package comment)_`).

## Comment policy (minimal, anti-drift)

- **Mandatory comments: package doc only** (responsibility +
  invariants, 2–4 lines) — that's what extraction reads. No
  per-function/type comment blocks: they duplicate spec and rot.
- **Structure is enforced, not described:** folder layout
  (`cmd/` wiring, `internal/adapters/`, `internal/domain/`) +
  import direction checked mechanically
  (`arch-extract.py --check`: domain imports nothing outward,
  acyclic graph). The arrangement *is* the architecture;
  comments only name it.
- **System boundary naming:** optional `arch.json` at module root
  (`{"system": "...", "boundary": "..."}`) — the single declarative
  override for GUI/boundary labels; absent ⇒ derived from code.
- **One-page arch doc** = generated extracted page (package map +
  graph + routes) + GUI link + hand narrative head (five-year-old +
  intent links). If a fact can be derived, never hand-write it.

## Extraction conventions (what code must do — yes, specific)

Extraction is heuristic; these conventions are what it latches onto.
Less convention = more guessing = more drift risk.

**Go (production path):**
- Package doc comment first block: responsibility + invariants.
- Entrypoints under `cmd/<name>/` (become containers).
- Routes declared detectably: `HandleFunc("METHOD /path")`, a
  `RouteInfo{Method, Path}` table, or `{http.MethodX, "/path"}` rows.
- `HandleFunc("/path")` appears with a dash in the method column when
  the handler selects the method.
- Internal deps via module import paths (import graph).

**Python (fallback path):**
- Module docstring = package doc equivalent.
- Entrypoints: files named `main`/`server`/`app`/`__main__`.
- Routes: `@app.get("/x")`-style decorators (method from decorator).
- Imports absolute (`from app.db import ...` resolves by module path).

**Any language:** optional `arch.json` at module root overrides
system/datastore/external naming when heuristics mislabel reality:
`{"system": "...", "datastores": [...], "externals": {"pkg": ["Title","edge label"]}}`.

**Not extraction targets (yet):** TypeScript/Java/Rust modules —
add an adapter to `arch-extract.py`/`arch-gui.py` producing the same
JSON shape ({module, packages:[path,short,doc,imports,routes]});
rendering is language-agnostic once that shape exists.

## Function comment template (validator-checked form)

Exported functions carry doc comments in this shape (Go convention +
explicit I/O — what `method/check-comments.py` validates):

```go
// ClaimNext pulls the highest-priority claimable job for runner.
// Inputs: runner ID + capabilities (roster caps govern when enrolled).
// Returns: job + fence, or ErrNoJob / ErrUnknownRunner.
```

Validator checks **form only**: doc present, first line starts with
the function name, Inputs/Returns lines present (thin = warning).
It cannot check truth — does the comment match the code? That's
tests + persona review. `--strict` fails on missing/misnamed only.
Extractor surfaces these docs in the GUI's API-surface panel, so
renaming a function without its comment breaks the name check and
shows up immediately.

## ARC (arch-viewer analyser) as extraction adapter

For Go modules, ARC (`arc-analyse-go` in the arch-viewer repo) is a
richer extractor than `arch-extract.py`: call-graph relationships
with file:line call sites, SQL tables as datastores, inferred
boundaries flagged as findings. Pipeline:

```bash
go run ./cmd/arc-analyse-go --infer --allow-errors <module> > arc-model.json
python3 method/arc-render.py arc-model.json --out <module>/arch-arc.html
```

`method/arc-render.py` renders that model as a standalone C4 HTML
page (containers/chips/datastores/labelled call edges, click →
relationships + call sites). The full ARC workbench (2D/3D, drift,
fitness rules) runs from its own repo; this repo consumes its model.
Our regex extractor remains the dependency-free fallback.


## Archify (tt-a1i/archify) — the renderer skill

Distinct from ARC (local analyser): Archify is the agent skill that
renders validated interactive architecture HTML from a JSON candidate
(`finalize` gates: validate → deliver → strict check → browser-check).
Pipeline used for impl-5 (`warp-queue/implementation-5/archify.html`):

```bash
go run ./cmd/arc-analyse-go --infer --allow-errors <module> > arc-model.json  # ARC (optional evidence)
node <archify>/bin/archify.mjs finalize architecture <candidate.json> <out.html> --repo-root . --quality showcase --json
```

Candidate JSON is committed (`archify/candidate.json`) with
source-backed provenance (`meta.repository` pinned revision +
per-component `sources`); the HTML is regenerated by finalize, never
hand-edited. ARC remains the analysis engine; Archify is presentation.
