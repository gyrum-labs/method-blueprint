# golden-rules — executable keeping-it-skinny rules (method-owned)

> **Precedence (single source):** `rules.json` descriptions are
> normative for shipped rules. This README = invocation + summaries.
> Instance prose (e.g. `warp-queue/docs/warp-actions-architecture.md` §9)
> is a worked example, never the source when they disagree.
> `rules.template.json` = generic starter (GR1/GR3/GR4/GR6);
> `rules.json` = this repo's warp profile (adds GR2/GR5 instance
> patterns) — tune per project, keep checker+rules together.

## Run (gate, not lint)

```bash
python3 method/golden-rules/check.py --root <module>        # text findings
python3 method/golden-rules/check.py --root <module> --format json
python3 method/golden-rules/check.py --rules <profile.json> --root <module>
```

Exit 0 admits, 1 refuses, 2 = bad invocation (missing root/rules).
Zero-match for budget/test rules is a **finding** (vacuous-pass guard);
GR6 requires real `Test` functions. Count formatted source (gofmt
precondition) — compressed one-liners game the counter.
Each implementation's smoke runs this gate; scorecards record
sha256 of `check.py` + the rules file used (independent evidence,
no self-selected rules at exit time).

## Rules (one-liners; normative text in rules.json)

| ID | Law |
|---|---|
| GR1 | Domain imports no infrastructure |
| GR2 | One store — no external state encoding (profile patterns) |
| GR3 | Domain ≤ budget formatted non-test lines (one-in-one-out) |
| GR4 | No file over budget lines |
| GR5 | Submit ≠ publish (profile import bans) |
| GR6 | Domain packages carry real tests, test-first |

**Waivers:** amend `rules.json` + spec in the same change. No per-PR
skip flags. **Tests:** `check_test.py` — every rule type has a biting
test incl. bypass cases (empty root, stub tests, qualified imports).

## Counting to three (`incidents.py`)

Groups by signature, dedupes by occurrence ID (mandatory — records
without stable IDs are rejected), 90d window, naive timestamps = UTC.
Stages: 1 observe · 2 adapter-fix · ≥3 mechanism-eligible. Inputs
must be complete exports (not sampled logs). Core record =
`signature`/`id`/`at`; named adapters map instance shapes
(`warp_findings_record`, `audit_event_record`); envelope
`{"findings":[…]}` unwraps.

```bash
python3 method/golden-rules/incidents.py --input findings.json --input audit.jsonl --format json
python3 method/golden-rules/incidents_test.py
```

## Fleet port trigger

Port to devtools as a structural gate **when a devtools consumer
lands** (one-line trigger; until then invoke as above).
