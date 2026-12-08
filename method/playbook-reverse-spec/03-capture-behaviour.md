# 03 · Capture behaviour — golden fixtures from nothing

Fixtures are your oracle; without a dashboard, manufacture captures:

1. **Read-side snapshots:** call the read APIs / query the DB /
   tail the logs for the traced units. Save inputs+outputs as
   JSONL/text fixtures with timestamps removed or normalised.
2. **Determinism check:** capture twice, diff. Non-deterministic
   captures (map ordering, timestamps) get normalisation rules
   written down — or the fixture is not an oracle yet.
3. **Schema capture:** dump schema (migrations dir, `\d` output,
   ORM models) into the fixture set; note every status enum value
   actually present in data vs merely declared in code.
4. **Log capture:** sample real log lines per decision kind;
   these seed the logging contract (what fields exist today vs
   what the new spec requires — gap list!).
5. **Redact before storing:** record env/config **names, never values**;
   capture allowlisted fields only (never auth headers/cookies/raw
   credentials); run a secret/PII scan + independent review before any
   fixture is committed or shared; rotate anything accidentally
   captured. Redaction is a gate, not a hope at the end.

Artefact: `data/` fixtures + a capture README (command per fixture,
normalisation rules, date/source). If you cannot capture anything
(no access), say so — step 5 probes become the only evidence and
the spec must label every row accordingly.
