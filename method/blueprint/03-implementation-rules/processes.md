# Processes — hex design, data, think-about-x, optimize

Added after implementation-1: these processes were implicit; now they're
named, gated, and teachable. Hexagonal architecture is the shape; the
core stays pure (GR1) — **stuff goes into the core only if it is an
invariant, a type, or a port. Everything else lives in adapters.**

## P1 · Design the core (hexagon centre)

1. List invariants first (states, transitions, who may act) — the state
   machine *is* the design; code follows.
2. Define ports before adapters: `JobStore`, `AuditStore`, `Executor`,
   `CheckPublisher`, `EventSource`, `Clock`. A port is a contract:
   semantics (idempotency, ordering, errors) written down, not implied.
3. Core imports only stdlib + its own types (GR1, gate-enforced).
4. Test the core with fakes only (NFR-2). If a rule needs SQL/HTTP/git
   to test, the port boundary is wrong — fix the boundary, not the test.
5. Core-freeze applies (`rules.md`): failing test + evidence + gate pass.
6. **Design sign-off before code** (`persona-reviews.md` §0): the
   implementation plan — structure, schema, contracts, think-about-x,
   test plan, budgets, rollback — is approved by Adversarial, Clean
   Coder, YAGNI, and Design Patterns first. Architecture detail lives in
   `01-spec/architecture.md`; the round's plan lives with the round.
7. **High cohesion** — each package/file has one reason to change:
   domain = scheduling rules only; sqlite adapter = persistence only;
   httpapi = translation only. A file that changes for two reasons
   (e.g. SQL *and* policy) is split at the seam, not grown.
8. **Low coupling** — depend on ports, never concretes. Dependency
   direction is one-way: `adapters → domain`, `cmd → adapters+domain`;
   domain imports no adapter, adapters never import each other. If two
   modules must change together for one concept, the seam is wrong.
9. **Seams are deliberate** — every port is a seam placed at a volatility
   boundary (GitHub API, SQLite, HTTP, clock). Seams buy testability
   (fakes, NFR-2) and replaceability (father↔son adapters). No seam
   without a second implementation or a test fake today (YAGNI).
10. **Clean modular sections** — the directory tree *is* the module map
    (`domain/` core, `adapters/` edges, `cmd/` wiring, `app/` only when
    ≥2 entrypoints share use-cases). Small public surfaces, names say
    why, files ≤900 lines (GR4). A new top-level section needs a spec
    reason — sections are architecture, not convenience.
11. **Explain-to-a-five-year-old test** — every component must be
    explainable in plain words (what it does, who acts, what can go
    wrong) without jargon, in 2–4 sentences; the whole-system version
    opens `01-spec/architecture.md`. If a piece needs exceptions,
    caveats, or a paragraph of jargon to explain, it is doing too much:
    **split it** (cohesion failure, P1.7) or simplify it — never document
    around the complexity. The implementation plan (§0) must carry the
    five-year-old explanation per component; Design Patterns blocks
    any plan whose explanation doesn't pass.
12. **Ubiquitous language** — one word per concept, defined once in spec
    (claim ≠ submit ≠ publish; holder, fence, lease, penalty). Synonym
    drift (`Holder` vs `ClaimedBy`, "pass" vs "success-clears") is a
    design defect: fix the glossary, then the code follows.
13. **Typed port errors** — core returns sentinel/typed errors
    (`ErrStaleFence`, `ErrNoJob`…); adapters map to HTTP/SQL/vendor
    codes at the edge. Never match on error strings across a seam.
14. **Config at the edge, fail fast** — all env/flags read once in `cmd/`
    wiring, validated before serving (fail-closed, FR-11); no scattered
    `os.Getenv` in adapters, no silent defaults for secrets/tokens/db.
15. **Decisions carry reasons** — every journal/event detail explains
    *why* (fence value, penalty kind, passed=), so "why did it do that?"
    is answered from the record, not archaeology. Log lines correlate
    by `job_id` everywhere.
18. **Intent folder live from day one** — `intent/` (blueprint template,
    copied at duplication) records decisions/assumptions as made;
    implementation folders carry their own snapshot, updated during
    the build and cross-referenced from the scorecard ledger.
17. **Human-readable design doc** — the plan must be reviewable by a
    human without reading code: one-page overview, diagrams (state
    machine, sequence journey, component/hex map), a worked
    example (one job's full journey with real record shapes), and a
    glossary. If a human reviewer needs the code to understand the
    design, the design doc has failed — refine it (user's law:
    humans need picture + story, not prose walls).
16. **Contract tests per port** — one conformance suite per port
    (`JobStore`, `AuditStore`, publisher) run against *every*
    implementation (memory, SQLite, fake GitHub). A new adapter isn't
    done until the shared suite passes unmodified.

## P2 · Design the data (adapter-owned schema)

The **core never sees tables**. It sees `Job` and `AuditEvent` types and
the store ports. Schema is designed in the adapter, against the port
contract, and listed in `../01-spec/architecture.md` §Database schema.

Checklist per store adapter:
- Tables/columns, uniqueness (job `id`), append-order key (`seq`).
- Restart story: WAL, close/reopen tested; journal replay rebuilds state.
- Crash windows named (e.g. publish 201 before mark → adopt on retry).
- Migration rule: schema below is frozen contract (01-spec/architecture.md
  §Database schema). Changes need explicit spec amendment; in
  production: expand→migrate→contract, additive-first, one-version skew
  both ways, rollback stated, replay-identical before/after. The journal
  is append-only — never rewrite history, correct with new events.
- One process per DB file unless the port contract changes (spec note).

## P3 · Think about X (edge-case pass, before coding each step)

Run this list against every new mechanism; each hit becomes a test or a
spec line — teacher: implementation-1 smoke bug (P3.1):

1. **Hostile identifiers** — IDs containing `/`, `#`, spaces, unicode:
   opaque strings, always path-escaped by clients, parsed from the tail
   by servers. Never assume URL- or SQL-safe.
2. **Duplicates & retries** — every intake/publish path redelivered:
   idempotent by deterministic ID / `external_id`, adopt-don't-duplicate.
3. **Crash windows** — kill at each step of claim→execute→submit→publish;
   state must recover by lease expiry, fence, or journal replay.
4. **Clock** — lease/penalty math under fake clocks; expiry boundaries
   tested at ±1s, not approximately.
5. **Concurrency** — two runners, two publishers, claim vs expiry races;
   fence is the only arbiter.
6. **Secrets** — env allowlist, redaction at ingest (FR-15) before any
   real secret exists in the system.
7. **Scale** — queue depth, journal growth, claim latency (see P4).
8. **Contracts before adapters** — Run A's #1 defect source was guessed
   HTTP/findings/GitHub contracts. Rule: routes, payload shapes, and
   external endpoints are named normatively in `01-spec/architecture.md`
   §Interfaces *before* the adapter is coded. An adapter built against a
   guessed contract is rework waiting to happen.
9. **Journal is load-bearing** — `enqueued` carries full job JSON, so job
   shape evolution is schema evolution (P2): additive only,
   replay-tolerant, or old journals stop rebuilding.

## P4 · Optimize (measure first, budgets named)

No speculative optimization (YAGNI). Optimize only on a measured breach
of a named budget, at the layer the measurement indicts:

| Budget | Trigger | First move (adapter side) |
|---|---|---|
| claim-next latency | p50 > 50ms at pilot depth | index `(state, priority, seq)`; don't touch core ordering rule |
| journal replay at boot | > 5s | snapshot + journal tail (events remain source of truth) |
| jobs list scan | queue > 10k | paged/filtered store query behind same port |
| audit read size | `GET /audit` > 10MB | cursor pagination on `seq` |

Core algorithmic changes (ordering, penalty math) require the incident
ladder like any mechanism. Known pilot-scale non-optimizations are
listed per-implementation in its README — measured, not hidden.

## Where things live (hex map)

```
cmd/                  wiring only (flags, env, serve/demo)
internal/domain/      CORE: Scheduler, types, ports (JobStore…), Rebuild
internal/adapters/    sqlite · httpapi · shell/runner · githubchecks · fake
internal/app/         use-case wiring when >1 entrypoint needs it
```

## Guru's bench (adopt when triggered by evidence — incident ladder applies)

Not laws yet. Each enters `rules.md`/P1 only after counted evidence
(P3 of the ladder), exactly like domain mechanisms:

- **Failure-mode table per component** (FMEA-lite in the plan): failure
  → detection → recovery, one row per transition. Adopt when a crash
  window escapes P3 review twice.
- **Backpressure beyond FR-3** — bounded intake queue, shed-load policy.
  Adopt when queue depth hurts claim latency (P4 trigger).
- **Generated diagrams** from code (package deps). Adopt when imports
  drift from the documented hex map once.
(Property-based tests and chaos/kill drills were on this bench;
promoted to required test layers 5–6 in `build-test-fix.md` by operator
decision — use all test styles.)- **Quarterly simplification audit** — LOC, seams, dead scaffolding per
  implementation folder. Adopt on a fixed cadence, not per-incident.

## P5 · Reverse-spec an existing system (no 01-spec/requirements — start from the live thing)

When only the running system + code exist, derive the spec *before*
rebuilding. Order matters: behaviour → decisions → spec → code.
Never copy code structure into the new spec; extract decisions.

1. **Freeze vocabulary from artefacts** — ticket statuses, incidents,
   runbooks, PR descriptions. The words the operators already use
   (queued/claimed/stuck…) become the spec glossary (P1.12).
2. **Capture golden behaviour** — snapshot live inputs + outputs
   (findings endpoint, audit/API reads, ticket states) into recorded
   fixtures. These become replay/oracle data (layer 4) — the new
   system is judged against the father, not against the new code.
3. **Decision table from code archaeology** — read the old code for
   *branches*, not structure: every state transition, who may act,
   every failure path (red/conflict/timeout/unreadable → disposition).
   Each branch becomes a spec row or an FR; unexplained branches are
   flagged guesses, resolved by probing (step 4), never by copying.
4. **Probe black-box** — feed synthetic edge cases (01-spec/data style:
   duplicates, stale holders, expired leases, unreadable provider)
   into the live/shadow system; record dispositions. Guesses become
   observed facts with fixtures.
5. **Write requirements from decisions** — FRs cite the decision table;
   invariants (fail-closed, submit≠publish…) become golden rules;
   schema/interfaces sections are written from *observed* contracts
   (routes, payloads, tables), verified against live responses.
6. **Shadow-diff before rebuild** — run old and new on the same
   recorded inputs; count disagreements by signature (incident
   ladder). Rebuild only when the *spec* explains the father —
   disagreements are spec bugs until proven code bugs.
7. **Then build** via the normal loop (design gate → implementation-N).
   The father keeps running throughout; rollback-to-father is free.

Deliverable of P5 is a thin-boy-shaped pack (`01-spec/` + `03-implementation-rules/`)
whose every FR traces to an observed decision or fixture — a spec
earned from reality, not invented.
