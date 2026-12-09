# Blueprint — the core templates for starting a new project pack

> Structure: **v0.1** (see repo-root README).

> Start here for a **new system**: duplicate this blueprint, fill the
> templates using the linked how-to docs, and you have a pack in the
> standard numbered shape — no blank-page invention, no copying a
> previous system's files by hand.

## Duplicate it

**Mode A (existing system)?** Run `../playbook-reverse-spec/` steps 1–5
first (incl. infer-intent in step 4) to seed `intent/` + `01-spec/`. Mode B: fill templates from the design plan.


```bash
python3 method/blueprint/duplicate-project.py <destination-dir> "<System Name>"
# e.g. python3 method/blueprint/duplicate-project.py ../orders-rebuild "Orders"
```

The script copies this tree to the destination, removes the
`.tmpl` suffix from filenames, and substitutes `<SYSTEM_NAME>` and
`<system-slug>`. It refuses non-empty destinations.

## What you get (numbered pack shape)

| Folder | Fill from (how-to) | Contents |
|---|---|---|
| `01-spec/` | playbook steps 1–5 (`../playbook-reverse-spec/`) | requirements, architecture (+five-year-old), event-system, logging, verification, `data/` fixtures |
| `02-project-plan/` | playbook step 06 + this template's phase table | what gets created per phase, tickets, evidence gates |
| `03-implementation-rules/` | canonical here in blueprint (single source; instance packs hold dated copies, fork via MOD) | brief, prompt, rules, processes, personas, build/test/fix |
| `04-modifications/` | template + README inside | change records (requirement-first), started empty |
| `05-dev-environment/` | skeleton here (extracted from guildworld-rebuild's filled instance, 2026-12-08; simplified after team review the same day); instances fill example commands/paths | one-page team spec (Jan permanent + PM/Researcher/Verifier hats), TDD + event-testing rules, gates.json/check.sh runner, run-record template — `runs/` evidence stays per-project |
| `intent/` | templates (decisions/assumptions) | why: goals, rejected alternatives, falsifiers — updated live during build |

## How to fill (each template links its instructions)

- Every `.tmpl` file opens with a **how-to-fill header** naming the
  playbook step / section that teaches its contents. Follow the link,
  extract evidence, write the row — never prose from memory.
- `03-implementation-rules/` is copied **at duplication time from
  thin-boy** (single source — change it there, never a blueprint copy).
  `04-modifications/templates/` ships with the blueprint.
  Existing packs fork per-file only via a MOD record (core-freeze).
- Worked examples (filled instances): `../../warp-queue/` (warp pack)
  and `../../warp-queue/thin-boy/` (target pack) in this repo.
- After duplication: delete this README's "duplicate" section from
  the copy (or keep — it becomes the pack map: replace with the
  instance's own door README following the thin-boy pattern).
