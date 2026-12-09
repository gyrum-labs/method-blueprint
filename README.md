# method-blueprint — start a new project from the proven pack

The starting material for new Gyrum Labs systems and rebuilds: the
method, a numbered project blueprint, the reverse-spec playbook for
existing systems, and the dev-environment (team spec + TDD + gates).
Extracted from `gyrum-labs/warp-rebuild`'s `method/` tree on
2026-12-08, including the quality-budget gates synced from the
guildworld-rebuild live instance the same day.

## Start a new project

```bash
python3 method/blueprint/duplicate-project.py <destination-dir> "<System Name>"
# e.g. python3 method/blueprint/duplicate-project.py ../orders-rebuild "Orders"
```

The script copies the blueprint pack to the destination, removes the
`.tmpl` suffix from filenames, and substitutes `<SYSTEM_NAME>` and
`<system-slug>`. It refuses non-empty destinations. Set `<impl-dir>`
and adapt the example gate commands to your project.

**Mode A — rebuilding an existing system:** work
`method/playbook-reverse-spec/` steps 1–5 first (orient → trace flow →
capture behaviour as golden fixtures → decision table → probe edges),
then step 6 writes the spec pack, step 7 verifies against the original
(differential/shadow proof). Every claim traces to observed evidence —
code, fixtures, or probes — never memory.

**Mode B — new system:** skip discovery; fill the blueprint templates
from the design plan and take them through the design gate
(`method/blueprint/03-implementation-rules/persona-reviews.md`).

## What's inside

| Path | What |
|---|---|
| `method/blueprint/` | Numbered pack templates: `01-spec` (requirements, architecture, events, logging, verification), `02-project-plan`, `03-implementation-rules` (brief, rules, processes, personas, build/test/fix), `04-modifications`, `05-dev-environment`, `intent/` (decisions + assumptions) |
| `method/blueprint/05-dev-environment/` | Team spec (Jan permanent + PM/Researcher/Verifier hats, owner), TDD + event-testing rules, `gates.json` + `check.sh` runner, run-record template. Includes **quality-budget gates** (no panic/TODO, ignored-error cap, file-size ratchet, coverage floor) — start each budget at your measured day-one value and ratchet down only |
| `method/playbook-reverse-spec/` | 7-step playbook: reverse-engineer an existing system into spec + golden-fixture tests (status: experimental v0.1, refine by use) |
| `method/golden-rules/` | Golden rules for builds |
| `method/README.md` | The method overview: build order, prior art, pitfalls |

## Provenance & sync

Extracted from `gyrum-labs/warp-rebuild` (`method/`) on 2026-12-08;
warp-rebuild now points here (`method/RELOCATED.md`). Worked example
of the filled instance: `gyrum-labs/guildworld-rebuild` (its
`dev-environment/` is the live version the `05-` template was
extracted from; budgets there are enforced by
`dev-environment/check.sh`). Template improvements land in the
guildworld live instance first, then sync here and to warp-rebuild's
pointer.
