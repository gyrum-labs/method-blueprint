# Method reviews log

> Structure **v0.1**. Each full-method review round recorded here:
> verdicts per persona + where fixes landed (commits). The manual
> itself (`03-implementation-rules/persona-reviews.md` in packs) is
> the living process; this log is its evidence trail.

| Date | Scope | Adversarial | Clean Coder | YAGNI | Design Patterns | DRY | Outcome |
|---|---|---|---|---|---|---|---|
| 2026-12-08 | method/ (first full pass) | FINDINGS (viewer exposure, probe safety, gate bypasses) | FINDINGS (stale refs, vacuous gates) | FINDINGS (viewer bulk, triple process docs, ceremony) | FINDINGS (blueprint instance-coupling, policy ownership) | FINDINGS (triple-sourced mappings, normative text ×4) | Fixes: `1a55e41`…`02a2eea` — canonical blueprint rules, hardened viewer, folded reverse-engineer, de-instanced gate, annex templates, probe/secret gates; suites + impl-4 smoke green |
