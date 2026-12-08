# 01 · Orient — map the territory (hours, not days)

No dashboard? Build your own map from the repo alone.

1. **Entrypoints:** `main` files, server binaries, cron/scheduler
   loops, CLI commands. List every loop that runs unattended —
   schedulers/crons are where queue behaviour hides (warp: 111
   server files, most single-concern crons).
2. **Stores:** DB migrations/schema, config files, env vars, queues.
   Schema is readable even when undocumented: tables = nouns,
   status columns = state machine candidates.
3. **Contracts:** OpenAPI/docs folders, route registrations, message
   kinds/topics. The route table *is* an interface spec draft.
4. **Tests as documentation:** existing tests encode intended
   behaviour — list test names by component; they often name the
   invariants nobody wrote down.
5. **Git archaeology:** `git log --oneline` themes, `git blame` on
   weird branches, commit messages around incidents. Scar tissue
   points at decisions.
6. **External edges:** every outbound call (forge, cloud, queues) —
   these become adapters/ports in the new design; note auth/scope.

Artefact: one-page map — components, stores, loops, edges, and
"where state lives". Unknowns listed, not glossed.
