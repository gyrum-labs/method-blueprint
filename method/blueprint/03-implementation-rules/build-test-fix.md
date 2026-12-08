# Build, test, fix — keeping the solid core while building

## Stage order (each stage ends behind its exit gate)

| Stage | Build | Exit gate |
|---|---|---|
| 0 | Brief + personas + non-goals (one page) | Decisions recorded in spec §1 |
| 1 | Domain core, test-first: enqueue/claim/lease/fence/submit/publish | Domain suite green; GR1–GR6 gate wired |
| 2 | Ports + fakes; journey test end-to-end on fakes | Fake-loop journey green offline |
| 3 | Real adapters: SQLite store, shell executor, HTTP API | Smoke green (`scripts/smoke.sh`) |
| 4 | Security slice: bearer auth, webhook HMAC, roster, FR-15 env/redaction | Negative tests (wrong actor, stale fence, bad HMAC) |
| 5 | Shadow: see real inputs, publish nothing; compare via `incidents.py` | Disagreement report by signature |
| 6 | Pilot: one sandbox repo, real publisher, scoped credential | Exactly one adopted check/job incl. forced retry |
| 7 | Expand one repo/job-kind at a time | Previous gate green; rollback tested |

## Test layers (ALL styles, all must pass; no layer substitutes for another)

1. **Domain unit** — every rule + negative case (stale fence, expired lease,
   roster refusal, wrong-actor publish, slot contention).
2. **Adapter + port-contract suites** — one conformance suite per port
   (`JobStore`, `AuditStore`, publisher) run against *every* implementation
   (memory, SQLite, fakes); plus SQLite reopen/race/audit-persistence and
   findings client vs live shape (processes P1.16).
3. **Journey** — serve + runner binaries, signed event → claimed → executed →
   submitted → scheduler-published → audit trail (`scripts/smoke.sh`),
   incl. unauthenticated-refused leg. Smoke hygiene (impl-2): sign with
   `curl --data-binary` (plain `--data` strips trailing newline → HMAC
   mismatch), and refuse to run against an already-serving port.
4. **Replay / golden-master** — feed `../01-spec/data/corpus.jsonl` (and recorded live
   journals) through `domain.Rebuild`; rebuilt state must equal live state.
5. **Property-based** — invariants under random interleavings: fence
   monotonicity/never-reused, idempotent publish (adopt, never duplicate),
   rebuild(journal) == live state, slot admission never exceeded, expired
   zombie writes always refused. Shrinking seeds committed on failure.
6. **Chaos / kill drills** — kill serve and/or runner mid-journey (after
   claim, mid-execution, after submit, after publish-201); recovery by
   lease expiry / fence / adoption must complete the job exactly once.
   Restart-replay leg: killed server replays journal to identical state.
   *(Chaos ≠ mutation testing: chaos breaks the running system;
   mutation — layer 8 — breaks the code to grade the tests.)*
7. **Structural gate** — `bash warp-actions/scripts/golden-rules.sh` in every
   smoke/CI run from stage 1. Exit-code findings, GR IDs in review comments.
8. **Mutation testing (periodic, domain package)** — automatically
   mutate core code (flip comparisons, negate conditions, off-by-one
   fences/penalties); surviving mutants = holes in layers 1+4+5, killed
   or documented-equivalent. Run per implementation round at scorecard
   time (too slow for every smoke); mutation score reported in README.

Commands: `go vet ./... && go test ./... -count=1`, then smoke, then gate.

## Fixing issues without eroding the core — the incident ladder

Count occurrences by **signature** with `golden-rules/incidents.py`
(90-day window, occurrence-ID dedup; `../01-spec/data/manifest.json` is the fixture):

1. **1st occurrence → observe.** Log, count, ticket. No mechanism.
2. **2nd → adapter-fix.** Fix in the adapter layer (vendor quirk, parsing,
   retry). Domain untouched.
3. **≥3 distinct → mechanism-eligible.** Only now may a domain rule change —
   with a failing test first + spec FR update + golden-rules pass.

This is the anti-scar-tissue rule: the live system grew a mechanism per
incident; the rebuild earns each one with evidence.

## Event sourcing — what is required, what is not

Required for anything being **rebuilt or verified against a live original**:

- The journal must record every decision-relevant mutation with enough payload
  to rebuild state and replay decisions (golden-master fidelity).
- Replay must be deterministic and side-effect-free (no re-append, no publish).
- Synthetic corpora (`synthetic/`, `01-spec/data/`) must be replayable fixtures with
  expected outcomes committed alongside.

Not required:

- Events as the sole store. A current-state read model (jobs table) beside the
  journal is fine — snapshots + journal tail is the standard upgrade path.
- Eventing for read-only/stateless components (findings reader, fake publisher).
- Rebuilding one-off scripts/prototypes that keep no decisions worth replaying.

Rule of thumb: **if a mistake in this component is diagnosed from its history,
it must record that history as replayable events.** Scheduler decisions: yes.
Stateless fetchers: no.

## Core-freeze

- Domain changes need: failing test + incident count or FR citation + gate pass.
- Port signature change ⇒ update every adapter + test + spec note, same change.
- One-in-one-out above the 900-line domain budget (GR3). Delete before adding.
- Waivers amend `rules.json` + spec together. No silent skips, no `--no-verify`.

## Rebuild experiments (docs-only vs docs+data)

Two from-scratch rebuilds in isolated folders, same acceptance bar, compared:

- **Run A — docs only:** pack documents, no `data/`, no prototype, no repo
  docs. Question: does the paper suffice?
- **Run B — docs + data:** same docs plus `01-spec/data/corpus.jsonl` +
  `manifest.json`, fresh folder. Question: does the corpus catch edge cases
  (FR-8 timeouts, dedup, ladder stages) that prose misses?

Compare: FR coverage (FR-1…18 per run), builder guesses/blockers, LOC,
defects found only via replay. Every guess becomes a spec fix in the same
round. Staged at `/tmp/opencode/rebuild-a` (A) and `/tmp/opencode/rebuild-b`
(B); B starts only after A is scored.

## Iteration loop (implementation-1, -2, -3, …)

Repeat the from-scratch build, each round smarter than the last:

1. **Design + sign-off first** (`persona-reviews.md` §0): implementation
   plan (scope, hex architecture, schema, contracts, think-about-x, test
   plan, budgets, rollback) approved by Adversarial, Clean Coder, YAGNI,
   and Design Patterns. No sign-off, no code.
2. **Build `implementation-N` fresh** from `thin-boy/01-spec/` +
   `thin-boy/03-implementation-rules/` only. No peeking at prior
   implementations or the prototype — the docs must carry the design.
3. **Score it** in its README: FR coverage, builder guesses/blockers,
   LOC vs GR3 budget, gate/smoke results, defects found only by replay.
4. **Feed learnings back**: every guess becomes a 01-spec/rules/processes
   fix in `thin-boy/` *before* the next round. Docs get clearer; builds
   get better. That ratchet is the point.
5. **Introduce replay data as soon as it exists** (we have it):
   - implementation-1: docs only (baseline — done).
   - implementation-2: docs **+ data** — `01-spec/data/` corpus replay is a
     required test layer; incident-ladder stages must match the manifest.
   - implementation-3: docs + data **+ recorded journals** — replay
     implementation-2's real audit journal; rebuilt state must match
     live state exactly (golden-master). New journals from -2/-3 join
     the fixture set for later rounds.
6. Stop when a round produces zero guesses and full FR coverage with
   replay green — then the pack is proven sufficient and implementation-N
   is the production candidate.
  Run A (docs-only, pre-processes pack): FR-1…12/14…18 implemented+tested,
  domain 642 lines, 21 guesses — top: job-ID formula, HTTP surface, findings
  shape, GitHub Checks endpoints, penalty ramp. All five are now normative
  in `01-spec/architecture.md` §Interfaces + FR-1/8/14 rows above.

   LOC trend watch (GR3): impl-1 589 → Run A 642 → impl-2 887/900 domain
   lines. The budget binds: impl-3's plan must budget domain lines up
   front and prefer dedupe/shared folds over new mechanisms.
