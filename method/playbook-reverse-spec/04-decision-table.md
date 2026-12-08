# 04 · Decision table — branches become spec rows

For every branch found in step 2, one row (template:
`templates/decision-table.md`):

- **Trigger/state** — where in the journey
- **Condition** — exact guard, quoted from code (file:line)
- **Disposition** — proceed / reject / defer / retry / escalate…
- **Actor** — who/what decides
- **Evidence** — code ref, fixture, or probe (step 5 pending = `?`)

Rules:
- Copy *decisions*, never structure: "unreadable checks → hold
  position, retry" is a spec row; the old if/else nesting is not.
- Repeated patterns collapse: same disposition in 5 crons = one
  row + five refs. Repetition is a complexity smell to note for
  the rebuild, not to replicate.
- Dead branches (unreachable, flag-off) are marked vestigial —
  spec rows only if behaviour is observable.
- Every `?` row gets a probe in step 5 or an explicit
  "accepted unknown" with risk note. No silent guesses.

Also extract: **invariants** (things never violated in any branch:
fail-closed, one-writer, audit-always) — these become golden rules.
And the **failure catalogue**: every timeout/conflict/corruption
path → signature for future incident counting.

## Inferring intent (Mode-A delta, folded from reverse-engineer/)

When no intent records exist, infer them here: from branch names,
comments, git history, and operator artefacts, write
`intent/DECISIONS.md` rows marked **inferred** (choice suspected,
alternatives, evidence) and `intent/ASSUMPTIONS.md` rows for the
unproven — each with its falsifier probe (step 5). Inferred intent
is promoted to recorded fact only by a probe; until then the new
spec must treat it as assertion, exactly like MOD-0008-class pins.
(This subsection replaces the former `method/reverse-engineer/`
folder — one step numbering, playbook is the single source.)
