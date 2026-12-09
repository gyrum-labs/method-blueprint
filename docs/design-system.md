# Method Blueprint design system

## Atomic design breakdown

The pack itself is a set of documents and scripts. In the optional documentation viewer, navigation links and search controls form a browser sidebar alongside the rendered document pane.

## Hexagonal architecture

The Python duplicator reads the canonical blueprint tree and writes a new tree through standard-library filesystem operations. The generated shell runner reads each project's gate manifest and invokes its declared commands.

## Developer specifics

Use Python 3 and Bash. Run `bash tests/blueprint.test.sh` to exercise the golden-rules checks and project duplication. Run `gyrum-orient --check` to verify generated orientation metadata.

## Local review

Run the declared test command before publishing a change. Set
`GYRUM_REVIEW_CI_EVIDENCE=off` for a `gyrum-review-pr` invocation
when you want its test gates to execute locally. The fast checks in
`tests/review-local-gates.txt` also run during Gyrum review.

The GitHub workflow runs on branches pushed to this repository. Fork contributors can run the same test command locally.
