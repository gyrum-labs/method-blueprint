# Reverse-spec playbook — extract the spec when there isn't one

> Structure: **v0.1** (see repo-root README).

> **Status: experimental.** These details live in this repo for
> experimentation at the moment — refine by using them on real
> systems (warp-rebuild is the first case), promote or discard
> based on what the experiments teach. Not yet a production standard.

For a system with **no spec, no dashboard, no runbook** — only code,
git history, tests, config, and whatever logs/state you can reach.
Goal: a numbered pack (`01-spec/` + `02-project-plan/` + `03-implementation-rules/` + `04-modifications/`) (see `../../warp-queue/thin-boy/`
for the shape) whose every row traces to observed evidence.

Work the steps in order. Each step ends with a written artefact —
extraction is not done until it's written down with its source.

| Step | File | Artefact at end |
|---|---|---|
| 1 Orient | `01-orient.md` | System map: entrypoints, components, stores, schedulers |
| 2 Trace flow | `02-trace-flow.md` | End-to-end journey(s) with actor/state per hop |
| 3 Capture behaviour | `03-capture-behaviour.md` | Golden fixtures (inputs→outputs), deterministic |
| 4 Decision table | `04-decision-table.md` | Every branch → disposition, traced to code/probe |
| 5 Probe edges | `05-probe-edge-cases.md` | Edge dispositions observed, guesses resolved/killed |
| 6 Write the spec | `06-write-spec.md` | Pack: requirements, architecture, logging, events, data |
| 7 Verify against original | `07-verify-against-original.md` | Differential/shadow proof vs the original; disagreement ledger seeded |

Assemble order inside the pack: `01-spec/` (what it is) → `02-project-plan/` (what gets created per phase, gates) → `03-implementation-rules/` (how to build).

Then hand the pack to the design gate (`../../warp-queue/thin-boy/03-implementation-rules/persona-reviews.md` §0)
and build `implementation-1…N` per the iteration loop. This playbook
ends where the pack begins — it does not build anything.

## Two ways in (pick your mode explicitly)

| | **Mode A — rebuild an existing solution** | **Mode B — new solution** |
|---|---|---|
| Spec source | **Discovered**: contracts, DB schema, routes are read from the living system + code and frozen *as observed* | **Designed**: contracts/schema are moldable — shaped deliberately in the design plan |
| DB/schema | Existing migrations are evidence; target schema may differ only via spec amendment + migration rules (backward compat in prod) | Schema designed in plan, then frozen by the same law once signed off |
| Risk | Copying scars; undocumented `?`s | Inventing contracts nobody needs (YAGNI's prey) |
| Playbook | Steps 1–6 here (reverse-spec) | Skip 1–5 discovery; start at design gate with §0 plan template |
| Both end at | → numbered pack (`01-spec/`…`04-modifications/`) → four-persona sign-off → `implementation-N` rounds → shadow-diff vs Mode A fixtures, or pilot gate for Mode B |

Mode B mould becomes Mode A law at sign-off: once the design freezes
schema/contracts, they evolve only by amendment + migration — moldable
*before* the gate, contractual *after* it. Never moldable in prod.

Rules throughout: copy behaviour, never code structure; every claim
gets a source (file:line, fixture, probe result); unexplained =
flagged guess, resolved by probing, not by reading harder.
