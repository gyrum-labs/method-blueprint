> **Precedence:** per-system `01-spec/` + `rules.json` win over this summary; this file states intent, instances carry proof.

# Project requirements — take a project, document it, reimplement it

## Objective

For any existing system (documented or not): **extract what it does
into a reviewable spec pack, then rebuild it fresh from that pack
alone**, with the rebuild proven against the original's behaviour.
The method is the product; warp/warp-actions are the worked examples.

## Functional requirements (meta-project)

| ID | Requirement | Proof |
|---|---|---|
| PR-1 | **Document any system without a spec**: reverse-spec from code, history, tests, logs, live behaviour (playbook steps 1–5) into `spec/` + investigation log with decision traceability | `playbook-reverse-spec/`, `warp-rebuild/` instances |
| PR-2 | **Reimplement from the pack alone**: fresh `implementation-N` per round, no peeking at prior implementations; docs must carry the design | impl-1/-2/-3 scorecards in this repo |
| PR-3 | **Design before code**: implementation plan signed by Adversarial, Clean Coder, YAGNI, Design Patterns before any code (Mode B) or after discovery (Mode A) | signed PLAN.md in the implementation folder |
| PR-4 | **Verify against the original**: recorded replay + shadow diff, disagreements signatured; zero unexplained to cut over | `../warp-queue/01-spec/verification.md` ledger |
| PR-5 | **Humans can see it**: five-year-old explanations, diagrams, arch-viewer rendering, worked examples — clarity is a gate, not polish | `method/docs-viewer/` rendering; P1.11/P1.17 |
| PR-6 | **Learn in the open**: every core change logged MOD-record-first (`04-modifications/`); every round's guesses fed back into spec before the next round | MOD-0001…0008; iteration loop |
| PR-7 | **Thin forever**: hex core, frozen schema/contracts, incident ladder, GR budget — the rebuild must not accrete the original's scars | golden-rules gate; GR3 trend watched |
| PR-8 | **Exit criterion**: a round with zero guesses, full FR coverage, all test layers green incl. replay — then the method hands over to pilot/shadow phases in each pack's `02-project-plan/` | impl-4 accepted (qualified); impl-5 in flight |

## Non-functional requirements

- **MNFR-1 Pack portability:** any new system gets a whole new pack
  folder (`<system>-rebuild/` shape); thin-boy/warp-rebuild are
  instances/templates, never overwritten.
- **MNFR-2 Evidence over assertion:** every spec row traces to code,
  fixture, or probe; guesses are labelled until promoted by evidence.
- **MNFR-3 Experimental honesty:** playbook/extraction details live
  in-repo marked experimental until rounds prove them (zero-guess).

## Success looks like

A stranger system → documented pack → fresh implementation that
passes differential verification against the original, explained
plainly enough for a five-year-old, with the full learning trail
(MODs, ledgers, scorecards) preserved for the next rewrite.
