# 05 · Probe edge cases — resolve every `?` by experiment

Reading code tells you intent; probing tells you truth. Per
`templates/probe-list.md`, for each `?` row and each catalogue
failure, run the smallest experiment that distinguishes:

| Probe class | Examples |
|---|---|
| Duplicate | Same intake twice → deduped? second verdict? |
| Stale actor | Old holder writes after requeue → refused? |
| Expired lease | Write at expiry boundary ±1s |
| Unreadable dependency | Provider down/403/garbage → defer, fail, or guess? |
| Hostile input | IDs with `/`/`#`, huge payloads, log-injection strings |
| Crash windows | Kill mid-step (after claim, after external 201…) → recovery? |
| Abuse | Flood intake, game priority fields, replay signed messages |
| Clock | Skewed clocks on lease/dwell decisions |

**Pre-probe gate (mandatory):** named owner approval recorded in the
probe list; sandbox/staging is the default — live probing only when
the unit's exits are reversible. **Never-live list:** flood, replay,
kill, and duplicate-write probes against units whose exits are
irreversible (merge, charge, deploy, publish) — sandbox or test-only
evidence for those, with blast radius + rollback recorded per probe.

Where live probing is unsafe: sandbox/staging copy, or the
component's own tests driven with adversarial fixtures — record
which evidence class each disposition rests on (live / sandbox /
test-only). Unsafe-to-probe rows stay `?` with risk notes; the
spec must say so.

Artefact: probe results appended to the decision table
(evidence column filled), failures of the *old* system logged as
candidate golden rules for the rebuild (its scars, named).
