# Agent prompt — reverse-spec a system, then rebuild it

Copy-paste, fill the `<…>`s. This is the instruction for P5
investigation → design gate → build loop (`processes.md` P5,
`persona-reviews.md` §0).

---

You are investigating an existing system and rebuilding it cleanly.
Work in phases; **do not write production code until Phase 3 sign-off**.

**System:** `<name>` — code at `<path/repo>`, live at `<endpoint/access or "code + tests only">`.

## Phase 1 — Investigate (no spec exists yet; derive it)

1. Freeze vocabulary from artefacts: statuses, incidents, runbooks,
   tickets/PRs. One word per concept; write the glossary first.
2. Capture golden behaviour: snapshot live inputs→outputs (API reads,
   state listings) into recorded fixtures under `01-spec/data/`.
   Deterministic: prove two back-to-back captures identical.
3. Decision table from the old code: every state transition, who may
   act, every failure disposition. Branches → spec rows. Unexplained
   branches = flagged guesses, never copied silently.
4. Probe: feed synthetic edge cases (duplicates, stale actors, expired
   leases, unreadable dependencies) at the live/shadow system; record
   dispositions as fixtures. Guesses become observed facts.

Deliverable: decision table + fixtures + guess list. **Stop and show
me this before writing any spec prose.**

## Phase 2 — Spec + design (earn the right to code)

Create a **whole new pack** — a fresh folder `<system>-rebuild/` at the
repo root (never overwrite an existing system's pack, e.g. `thin-boy/`
is warp's). Inside it, two core folders; fuller docs fine inside each:

- `01-spec/` — WHAT: `requirements.md` (FRs traced to decision-table rows,
  NFRs, acceptance), `architecture.md` (hex shape, state machine,
  schema tables, canonical interfaces — routes/payloads/endpoints
  named, never guessed; five-year-old explanation up top),
  `event-system.md` (export/import/replay contract), `data/`
  (schemas, synthetic corpus, manifest, recorded journals).
- `03-implementation-rules/` — HOW: agent brief, one-page rules
  (GR1–GR6 + quality laws), build/test/fix stages, persona reviews,
  processes (hex design, adapter-owned frozen schema, think-about-x,
  measured optimization, reverse-spec).

Also write `02-project-plan/project-plan.md` at the pack root — the sequenced run
between spec and implementation: phases, the tickets that carry them
(through whatever tracker the org uses), and an evidence gate per
phase. A plan that lives only in chat is not a plan.

Schema and interfaces are **frozen contract**: changes need spec
amendment; prod changes are migrations, backward compatible.

Then write the **implementation plan** (scope slice, hex structure,
schema, contracts, think-about-x pass, ALL test layers, budgets,
rollback) and get sign-off from four personas — Adversarial, Clean
Coder, YAGNI, Design Patterns. **No sign-off, no code.** Report
findings per persona; fix the plan, not the reviewers.

## Phase 3 — Build implementation-1, then iterate

Build `implementation-1/` fresh from `01-spec/` + `03-implementation-rules/`
only (hex: core = invariants/types/ports; adapters = HTTP/SQL/vendor;
`cmd/` wires). Test layers, all of them: domain unit + negatives,
port-contract suites vs every implementation, HTTP journey smoke,
replay/golden-master vs `01-spec/data/`, property-based invariants,
chaos/kill-recovery drills, GR structural gate; mutation score at
scorecard time. Score it in its README (FR coverage, guesses/blockers,
LOC vs budgets, gate results), feed every guess back into `01-spec/` +
rules, then repeat as implementation-2, -3… adding recorded-journal
replay. Stop when a round needs zero guesses with replay green.

Rules that never bend: domain imports no infrastructure; one store;
submit≠publish; fail closed on unknown evidence; event journal
replayable; if a piece can't be explained to a five-year-old, split it.

---

## Variant B — spec already exists (skip Phase 1)

Replace Phase 1–2 with: "Read `<pack>/01-spec/` + `<pack>/03-implementation-rules/`.
Write the implementation plan, get four-persona design sign-off, then
build `implementation-N/` fresh per Phase 3. No peeking at prior
implementations or the old system code beyond the pack."
