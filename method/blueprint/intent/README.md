# intent/ — why (decisions, assumptions, rejected alternatives)

> How to fill: update this folder **as you work** — every design
> decision lands here the day it's made, not at the end. Spec says
> *what*; MODs record *amendments*; this folder records *intent*:
> goals, decisions with rejected alternatives, and assumptions with
> their falsifiers. A rewrite reads intent first.

| File | Contents |
|---|---|
| `DECISIONS.md` | Decision log: decision, alternatives rejected, evidence |
| `ASSUMPTIONS.md` | Assumption, why believed, what would falsify it (probe/shadow) |

Rules: append-only history (supersede by new row, never rewrite);
each row cites its MOD/spec section; implementation folders carry a
snapshot of intent at build time, updated during the build.
