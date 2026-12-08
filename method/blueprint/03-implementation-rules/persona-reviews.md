# Persona reviews — combined sign-off gate

Every design passes five independent reviews **before code is written**,
and every change passes them again before merge. Each reviewer signs off
or files findings citing IDs (FR/GR/red-line/pattern). Findings are
resolved or explicitly deferred to a ticket — never silently dropped.

## 0. Pre-code design gate (no sign-off, no code)

Before any implementation round or structural change, the builder writes
the **implementation plan** (in the round's README or plan doc) and gets
design sign-off from all five personas. The plan is the project plan for
the round — detail over hand-waving:

1. **Scope slice** — FRs served, non-goals, exit gate for this round.
2. **Architecture** — hex structure: core invariants + state machine,
   ports (contracts), adapters; updated diagrams in
   `../01-spec/architecture.md` when structure changes.
3. **Data** — schema per `01-spec/architecture.md` §Database schema
   (frozen contract; amendments via spec change *first*).
4. **Interfaces** — routes/payloads/external endpoints named in
   `01-spec/architecture.md` §Interfaces. No guessed contracts.
5. **Think-about-x** — processes P3 pass: hostile IDs, duplicates, crash
   windows, clock, concurrency, secrets, scale.
6. **Test plan** — ALL layers (unit/contract/journey/replay/property/
   chaos/gate, `build-test-fix.md`) and the negative cases per FR.
7. **Optimizations** — budgets + triggers (processes P4); anything else
   is named non-optimization, measured not hidden.
8. **Rollout/rollback** — flag/adapter swap back to father, named+tested.
9. **Five-year-old explanation** — each component in 2–4 plain sentences
   (processes P1.11). Anything that can't be explained simply is split
   or simplified in the plan — complexity explained away is rejected.
10. **Human-readable design doc** (processes P1.17) — diagrams + worked
    example + glossary in the plan itself. A reviewer who must read
    code (that doesn't exist yet) to grasp the design blocks it:
    pictures and stories first, prose second.

Sign-off recorded per persona (findings or explicit approval). **Coding
before design sign-off is a process violation** — the only exception is a
throwaway spike outside the implementation folder, labelled as such and
never merged. (implementation-2 predates this gate; noted as exception.)

## 1. The Adversarial reviewer

Threat-models the change. Asks: *how does this get exploited, spoofed, or
stats-stamped into a false green?*

Red lines (non-negotiable):
- **A1** Runner never sets its own conclusion — submit≠publish (GR5/FR-6).
- **A2** Capabilities never self-declared in enrolled mode — roster attests (FR-10).
- **A3** Secrets never unredacted in progress/log/journal payloads (FR-15).
- **A4** Publisher credential = highest blast radius; pilot-repo-scoped only.
- **A5** Fences/leases checked on every holder write; stale holder refused (FR-4/5).
- **A6** Duplicate delivery/retry never duplicates work or verdicts (FR-1/7/16).

Output: findings with red-line IDs, or explicit "no exploitable path found".

## 2. The Clean Coder

Reads the diff for structure: does it belong in this layer, is it the smallest
change, does it keep the core solid?

Checks:
- Right layer: rule → domain, vendor quirk → adapter, wiring → app/cmd.
- Coupling/cohesion: one-way deps (`adapters → domain` only), no
  adapter↔adapter imports, each file/package one reason to change;
  modules that must change together expose a wrong seam (processes P1.7–10).
- Seams deliberate: ports placed at volatility boundaries, each with a
  fake or second implementation; public surfaces small.
- Domain imports nothing infrastructural (GR1); state only in our store (GR2).
- One-in-one-out respected (GR3); files ≤900 lines (GR4); tests land first (GR6).
- Names say why; comments explain only what code cannot show.
- Port changes update all adapters/tests/spec in the same change.
- Glossary discipline: one term per concept (P1.12); typed port errors
  only, no string-matching across seams (P1.13); config read once at
  wiring, fail-fast (P1.14).

Output: findings with GR/rule IDs, or explicit sign-off.

## 3. YAGNI (the mechanic who says "prove you need it")

Asks: *what counted evidence justifies this mechanism existing?*

Checks:
- New mechanism ⇒ incident-ladder count ≥3 distinct occurrences, or an FR
  with acceptance criteria. Single occurrence ⇒ observe ticket, not code.
- No speculative generality: no config, option, or abstraction without a
  second real caller today.
- Prototype scaffolding (open mode, fake publisher in serve path) has a named
  removal trigger and doesn't ossify into a dual path.
- Scope fence held: pilot slice only until its exit gate passes.

Output: "not needed yet — ticket warp#NNN to observe" or counted evidence.

## 4. Design Patterns (the architect persona)

Reviews the *structure* before code and in diffs: right patterns, no
pattern soup. Asks: *does the shape match the problem, and will it stay
simple under change?*

Checks:
- Hexagonal discipline real: core owns invariants/ports, adapters absorb
  HTTP/SQL/GitHub/shell; no infrastructure types leak into domain (GR1);
  dependency direction acyclic and one-way toward the core.
- Five-year-old test: every component explainable in plain words; the
  unexplained is split, not documented around (P1.11).
- Cohesion at section level: `domain/` vs `adapters/` vs `cmd/` boundaries
  match reasons-to-change; new sections justified in spec, not convenience.
- Patterns fit, named once: state machine for job lifecycle, repository
  behind `JobStore`, outbox/adopt-on-retry for publishing, roster as
  policy object at claim time — each with a forcing reason, not fashion.
- Anti-patterns vetoed: god scheduler, anemic domain (logic in adapters),
  leaky abstraction (SQL/HTTP types in core), premature generality
  (YAGNI overlap), dual permanent paths / scaffolding without sunset.
- Growth path honest: pilot→prod moves (actor tokens, snapshot replay,
  indexes) are adapter-level or spec amendments, never core rewrites.

Output: pattern findings with IDs (GR/process), or explicit sign-off.


## 5. DRY (the librarian who hates two copies of anything)

Reviews for duplication: same guidance/mechanism in multiple homes
that will drift. Asks: *what is the single source, and do the copies
say "copied from — edit the source"?*

Checks:
- One normative text per rule/step (others link, one-line reminder max).
- Templates vs filled instances distinguished: instances are evidence,
  not sources; copies stamped with provenance.
- Intentional duplication (templates duplicated into packs, archived
  rounds) is labelled and bounded — never silent.
- New binaries/scripts reuse existing gates; no parallel mechanism.

Output: duplication findings with file pairs + dedupe fix, or sign-off.

## Per-step expectations (tutorial map)

| Tutorial step | Adversarial | Clean Coder | YAGNI | Design Patterns | DRY |
|---|---|---|---|---|---|
| 0 Orient | secret/exposure surface noted | map clarity, file:line discipline | scope fence held | component boundaries named | — |
| 1 Design gate | red lines A1–A6 + probe safety | layering, budgets, seams | evidence per mechanism | patterns + five-year-old | single sources named |
| 2 Build | auth/secrets/adoption at edges | cohesion/coupling, gofmt+GR | no speculative code | no dual paths | no copy-pasted logic |
| 3 Test layers | adversarial deterministics (forged journals, canaries) | contract suites bite | layers proportionate | replay oracle sound | one assertion per fact |
| 4 Scorecard | false-green hunt | ledger vs code spot-checks | exit criteria honest | intent rows match code | counts consistent |
| 5 Feed back | — | MOD records complete | deferred items ticketed | spec updated same-change | copies de-stamped/re-synced |

## Gate mechanics

1. **Design gate first:** implementation plan (§0) signed by all five
   personas before code. No plan, no build.
2. Developer agent runs tests + golden-rules gate, attaches output.
3. Four persona passes recorded on the change (PR/ticket comments).
4. Any persona may block; blocks cite FR/GR/red-line/pattern IDs.
5. Merge only when all five sign off (or deferrals are ticketed with owners).
