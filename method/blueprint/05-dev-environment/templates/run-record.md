# Run record — <task id> <short title>

## Brief (PM)

- PM actor/session: <id> · Developer actor/session: <id>
- Revision/manifest: <git rev, or gates-log id + manifest hash — never "n/a">

| # | Criterion | Expected result | Verdict |
|---|---|---|---|
| C1 | | | |

## Developer (Jan) — TDD evidence

1. Red: test `<path>::<Test>` · command `<cmd>` → observed failure:
2. Green: same command → observed result:
3. Refactor + delivery gates: `bash 05-dev-environment/check.sh --delivery` →

Known gaps / unresolved items:

## Verifier (session ≠ Developer)

Own checks (in `<impl-dir>/tests/verify/<task>_test.go`, or pasted
verbatim below — never edits to Developer tests):

| # | Own check (command) | Observed | Verdict |
|---|---|---|---|
| C1 | | | PASS/FAIL |

Blockers:
