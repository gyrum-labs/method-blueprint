# 02 · Trace the flow — follow one unit of work end-to-end

Pick 2–3 real units (a ticket, an order, a job) that completed —
and at least one that failed or stalled. Trace each hop:

| Hop | Question to answer |
|---|---|
| Intake | How does work arrive? (API, webhook, queue, cron scan) Idempotent? |
| State changes | Who writes state, where, guarded by what? |
| Actors | Human, service, cron, external system? Identity/auth per hop? |
| Decisions | Every branch: success path + failure paths (red/timeout/unreadable/conflict) |
| Exits | Terminal states, side effects (merge, notify, charge, deploy) |
| Waiting | Where does work sit idle? Who/what wakes it? (poll, event, schedule) |

Techniques without a dashboard: read route handlers top-down;
follow the state column's writers (`grep` assignments); enable the
system's own debug logs levels in a sandbox; replay one unit in a
test harness if tests exist for the component.

Artefact: swimlane-style table per journey — actor, state in/out,
guard, side effect. Branches you cannot trace become probe targets
(step 5), listed explicitly.
