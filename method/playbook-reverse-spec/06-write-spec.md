# 06 · Write the spec — pack assembly & handoff

Convert artefacts into the two-folder pack (shape:
`../../warp-queue/thin-boy/`). Mapping:

| Artefact | Becomes |
|---|---|
| Decision table | `01-spec/requirements.md` rows (traceable IDs) |
| Journeys + map | `01-spec/architecture.md` (incl. five-year-old version) |
| Schema + contracts (verified live) | `01-spec/architecture.md` §Database schema + §Interfaces |
| Fixtures + capture README | `01-spec/data/` |
| Log capture + gaps | `01-spec/logging.md` (what must be logged; uses) |
| Invariants | `03-implementation-rules/rules.md` golden/quality laws |
| Failure catalogue | incident signatures; test-layer negatives |
| Phases, tickets, gates — **what gets created per phase, in what order, proven how** (`01-spec/`=what it is, `03-…/`=how to build) | `02-project-plan/project-plan.md` (pack root, between `01-spec/` and `03-implementation-rules/`); each phase lists its deliverables explicitly |
| Probe debt (`?` rows) | INVESTIGATION open-guesses with owners |

Assembly rules:
- Every FR cites its decision row + evidence class. Untraced rows
  are deleted, not kept "for completeness".
- As-is architecture described honestly (cron count, coupling
  smells) — the *target* shape is a separate section pointing at
  the thin design, never blended into the as-is description.
- Freeze schema/interfaces as contract (amendment + migration
  rules); note where the old system already violates its own
  contract — those are findings, recorded not hidden.

Handoff: design gate (`persona-reviews.md` §0) in `03-implementation-rules/`,
then `implementation-1…N` rounds with shadow-diff against the
fixtures. Investigation ends; the ratchet (score → feed back →
rebuild) takes over.
