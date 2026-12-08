# 04 · Modifications — the change log the next rewrite reads first

Every change to the **core** (`01-spec/`, ports, schema, contracts)
starts as a modification record here, *before* code. A change with no
record does not land. Requirement → evidence → change → proof,
in that order, every time.

## How to use

1. Copy `templates/modification.md` → `NNNN-<slug>.md` (next number).
2. Fill it *before* coding: requirement ref (FR/GR + spec section),
   evidence, exact change, affected files/ports/schema, proof tests.
3. Link it from the commit message (`MOD-NNNN`) and the round's
   scorecard. The next rewrite reads this folder as input.
4. Schema/contract changes additionally follow the freeze law
   (`01-spec/architecture.md`): amendment + migration + backward compat.

## Index

| MOD | Title | Requirement | Origin |
|---|---|---|---|
| _(empty — first change creates MOD-0001)_ | | | |
