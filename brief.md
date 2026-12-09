# Method Blueprint project brief

## Problem

New projects and rebuilds need a repeatable starting pack that preserves the same specification, delivery and verification conventions across projects.

## Users

Project maintainers are the primary users. Developers and verifiers use the generated rules, gate manifest and run-record template during delivery.

## Success metrics

The local suite passes. Duplication produces a usable numbered pack with a populated project name, gate manifest and intent templates. The duplicator refuses an occupied destination.

## Scope

The scope covers the blueprint templates, reverse-spec playbook, gate runner and supporting method tools. Each project supplies its own implementation and gate commands.

## Out of scope

Consuming repositories own their own domain code, live data, project-specific test fixtures and deployment configuration.
