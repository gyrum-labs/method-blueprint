# Agent brief — rebuild warp-queue from scratch

> Hand this document to a developer or reviewer agent. It is the contract: mission, scope, non-negotiables, working loop, and definition of done. Detail lives in the sibling documents in this folder.

## Mission

Build **warp-actions**: a separate scheduler service that admits CI jobs, lets enrolled runners pull them by capability under lease+fence, records holder-fenced result claims, and publishes exactly one verdict per job. Pilot slice: shell-step `train-validation` jobs on one sandbox repository. Expand only through exit gates.

## Non-negotiables

The thin-boy laws live on one page: **`rules.md`** — GR1–GR6, the incident
ladder, core-freeze, and persona vetoes. Read it before your first change;
`golden-rules/check.py` enforces it mechanically. Waiving a rule = amending
`rules.json` + spec in the same change. No silent skips.

## The working loop (every change, no exceptions)

0. **Design + sign-off first.** Write the implementation plan
   (`persona-reviews.md` §0), update `../01-spec/architecture.md` if shape,
   schema, or interfaces change, and get all four persona sign-offs
   (Adversarial, Clean Coder, YAGNI, Design Patterns). No sign-off, no code.
1. **State the evidence.** Which FR(s) does this change serve? Which incident/finding/signature motivates it? If it's a new mechanism, run `golden-rules/incidents.py` and attach the count — rung ≥3 distinct occurrences or it doesn't enter the domain (see `build-test-fix.md`).
2. **Failing test first** at the right layer (domain rule → unit; user path → journey; recorded history → replay).
3. **Smallest change** that satisfies the test, at the right layer: domain rule → domain; vendor/API quirk → adapter; wiring → app/cmd.
4. **Run the gates:** `go vet ./...`, `go test ./...`, `bash warp-actions/scripts/golden-rules.sh`, demo/smoke still green.
5. **Persona pass** (`persona-reviews.md`): all four personas sign off the
   diff or file findings with rule IDs.
6. **Commit small**, paragraph-split message citing FR/GR IDs. Push only via the structural flow for the target repo.

## Core-freeze

The centre is protected by the laws in `rules.md` (core-freeze + incident
ladder). In short: domain changes need a failing test and counted evidence;
ports are contracts; scaffolding sunsets on named triggers.

## Definition of done (per slice)

- [ ] Acceptance criteria for the FR(s) pass, including negative cases (wrong actor, stale fence, expired lease, duplicate delivery).
- [ ] Journey/demo green (`scripts/smoke.sh` or the slice's equivalent).
- [ ] All test layers green incl. property + chaos/kill legs (`build-test-fix.md` layers 5–6) where the slice touches claims/publish/replay.
- [ ] Golden-rules gate green; any new mechanism cites its incident count.
- [ ] Persona reviews recorded (Adversarial/Clean Coder/YAGNI/Design Patterns) with findings resolved or explicitly deferred to tickets.
- [ ] Five-year-old explanation written for any new/changed component; anything not simply explainable was split or simplified (`processes.md` P1.11).
- [ ] Spec/requirements updated in the same change when behaviour changes; traceability row updated.
- [ ] Rollback named: flag, adapter swap, or revert commit — and tested where feasible.

## What not to do

- Don't encode queue state in GitHub labels/comments (GR2).
- Don't let runners publish, self-attest capabilities in enrolled mode, or bypass the scheduler (GR5/FR-10).
- Don't add a mechanism for a single occurrence — observe it, count it (`incidents.py`), let it earn rungs.
- Don't couple the domain to a vendor SDK; adapters only.
- Don't expand scope past the pilot slice without passing the previous exit gate.

## Further reading (in order)

`rules.md` → `../01-spec/requirements.md` → `../01-spec/architecture.md` → `../01-spec/event-system.md` → `build-test-fix.md` → `persona-reviews.md` → `../01-spec/data/README.md`.
