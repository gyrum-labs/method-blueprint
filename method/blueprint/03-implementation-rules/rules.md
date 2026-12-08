# Rules — the thin-boy laws (one page)

> **One door, one page, one gate.** This page is the sorted summary an agent
> reads first. Executable truth is `golden-rules/rules.json` (checked by
> `golden-rules/check.py`); behavioural truth is `../01-spec/requirements.md`.
> If this page and either disagree, those win and this page is fixed.

## The six golden rules (GR1–GR6)

| Rule | Law | Why the son stays thin |
|---|---|---|
| GR1 | Domain imports no infrastructure (no HTTP/SQL/exec/fs) | Vendor churn can't seep into the core |
| GR2 | One store — state never encoded in external labels/comments | No census/label-drift bug class |
| GR3 | Domain ≤900 non-test lines; breach ⇒ delete equivalent mass | One-in-one-out: growth must pay rent |
| GR4 | No file over 900 lines | Nothing becomes a junk drawer |
| GR5 | Submit ≠ publish — the worker never grades its own work | No false greens |
| GR6 | Every domain package carries tests; mechanisms land test-first | Rules are proven, not asserted |

Waiving any rule = amend `rules.json` + spec in the same change. No silent
skips, no `--no-verify`.

## Quality laws (hex structure — detail in `processes.md` P1.7–10)

- **Hex first:** core = invariants/types/ports; adapters = HTTP/SQL/
  GitHub/shell; `cmd/` only wires. One-way deps: adapters → domain.
- **High cohesion:** one package/file, one reason to change.
- **Low coupling:** depend on ports, never concretes or sibling adapters.
- **Seams deliberate:** ports at volatility boundaries, faked for tests —
  no seam without a second implementation or fake today.
- **Clean sections:** directory tree is the module map; small surfaces.
- **Five-year-old test:** if a piece can't be explained plainly in a few
  sentences, split or simplify it — never document around complexity.

## The incident ladder (how fixes may grow)

Count by signature with `golden-rules/incidents.py` (90-day window, deduped):

1. **1 occurrence → observe.** Ticket it, count it. No code.
2. **2 → adapter-fix.** Absorb it in the adapter layer. Domain untouched.
3. **≥3 distinct → mechanism-eligible.** Only now may a domain rule change —
   failing test first, FR citation, gate green.

This is the anti-fat law: the father grew one mechanism per incident; the son
earns each with counted evidence.

## Core-freeze (protecting the solid centre)

- Domain changes only with failing test + incident count or FR + gate pass.
- Every core/spec change starts as a modification record in `../04-modifications/` (requirement → evidence → change → proof) *before* code; commit cites MOD-NNNN so the next rewrite inherits the why.
- Port signature change ⇒ every adapter + test + spec note, same change.
- Knowledge needed in an adapter belongs in the domain — move the rule, keep
  adapters dumb. Prototype scaffolding (open mode, fakes in serve path) has a
  named removal trigger; nothing becomes a permanent dual path.

## Persona vetoes (one line each — full text in `persona-reviews.md`)

- **Adversarial** vetoes anything exploitable: self-grading, self-attested
  caps, leaked secrets, duplicate verdicts, stale-fence writes.
- **Clean Coder** vetoes wrong-layer, bloated, or coupled diffs (GR2–GR4,
  cohesion/coupling/seams per `processes.md` P1.7–10).
- **YAGNI** vetoes mechanisms without counted evidence or a second real caller.
- **Design Patterns** vetoes wrong-pattern or leaky structure (god
  scheduler, anemic core, infra types in domain, pattern soup).

## Inheritance law (father → son)

See `../01-spec/architecture.md` §Fat boy → thin boy. In one breath: the son
inherits the father's **decisions and vocabulary** (dispositions, fences,
fail-closed, host memory, canonical findings), never his **scars** (label
state, census derivation, per-incident mechanisms). They love each other by
keeping the shared language: findings endpoint, portable event records,
shadow diffing, rollback to the father at any time.
