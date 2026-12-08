# method/ — how to set up and run any project (reusable)

> Structure **v0.1**. Everything here works unchanged on the next
> system. If removing warp would break it, it does not live here —
> it belongs in `../warp-queue/`.

| Path | What |
|---|---|
| `playbook-reverse-spec/` | Extract a spec from a system that has none (steps 1–7) |
| `blueprint/` | Numbered pack templates + `duplicate-project.py` |
| `golden-rules/` | GR1–GR6 structural gate + incident-ladder counter |
| `01-requirements/` | Meta-project requirements (PR-1…8) |
| `docs-viewer/` | Shared arch-viewer (vendored; serve.sh repointed to repo root) |

## v0.1 processing rule

Live entry docs carry a `v0.1` structure stamp. To find unprocessed
material: `grep -L "v0.1" $(find . -name '*.md' | grep -v archive)` —
read each hit, classify generic (here) vs instance (`../warp-queue/`),
file it, stamp its entry doc. Archive content is exempt by design.
