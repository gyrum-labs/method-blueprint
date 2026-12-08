# 07 · Verify against the original — differential proof

A rebuild is only proven when it *behaves like the original* on the
same inputs. This step is a permanent pack section
(`01-spec/verification.md`), not a one-off test.

## The oracle hierarchy (strongest first)

1. **Live shadow** — original keeps running; new system consumes the
   same live inputs, decides, publishes nothing. Compare decisions.
2. **Recorded replay** — captured input streams (fixtures from
   step 3) fed to the new system offline; outputs diffed vs captured
   original outputs. Deterministic, safe, CI-runnable.
3. **Enacted scenarios** — synthetic edge cases (step 5 probes) run
   against both; dispositions must match or divergence is recorded.

## Differential harness essentials

- **Same input, both systems.** Record input stream once (events,
  webhooks, ticket ops); never re-derive inputs per system.
- **Compare projections, not internals.** Define the compared
  projection up front: disposition per unit, terminal state, external
  verdict/conclusion, lock/claim ownership. Normalise away generated
  IDs, timestamps, ordering ties — in writing, in the fixture README.
- **Classify every disagreement by signature** (`kind`+`reason`,
  incident-ladder semantics). Zero *unexplained* disagreements to
  pass; explained = spec bug (fix spec → rebuild) or accepted
  divergence (recorded ADR-style note in the pack, with rationale).
- **Safety:** new system publishes nothing until shadow is clean;
  canary = one repo/one kind with rollback flag to the original.

## Cutover gates (quantitative, from shadow data)

Disagreement rate by signature below threshold for a named window,
plus dwell/latency non-regression vs original baselines, plus
rollback drill executed. Numbers live in `01-spec/verification.md`
per pack — never vibes.

## Folder placement

- Playbook: this step (method).
- Every Mode-A pack: `01-spec/verification.md` (oracle, projection,
  thresholds, current disagreement ledger) + `01-spec/data/` fixtures.
- Mode-B (new system): section exists but oracle = spec fixtures
  (no original); shadow stage is skipped, pilot gate governs.
