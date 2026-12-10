# ADR-0011: GitFlow branching strategy

- **Status:** Accepted
- **Date:** 2026-12-09
- **Deciders:** Rory Brown
- **Epic:** all

## Context
A solo project with epics that end in releases, and a wish to be able to roll back one story or one epic easily. `docs/swebok/04-construction.md` originally described trunk-based development.

## Considered options
1. **Trunk-based development.** Pros: least ceremony, always integrating. Cons: no place to stage a release, and a rollback means reverting commits.
2. **GitHub Flow (feature branches straight to `main`).** Pros: simple. Cons: `main` is also the work in progress.
3. **GitFlow.** Pros: `main` holds releases only, `develop` is the integration branch, each story is a branch that merges with `--no-ff`, so a story is easy to see and revert. Cons: more branches and ceremony than a solo project strictly needs.

## Decision
Use GitFlow: `main` (releases, tagged), `develop` (integration), `feature/<story>` (one per story), `release/x.y.z` and `hotfix/*`. A feature branch is cut from `develop` and merged back with `--no-ff`. Each epic ends with a release branch, merged to `main` with a tag (`v0.1.0` after Epic 1).

## Consequences
- **Good:** clear history, tagged releases, and an easy rollback.
- **Bad:** extra merges. The convention is also heavier than trunk-based development.
- **Follow-ups:** `docs/swebok/04-construction.md` now points here for the workflow.

## Links
[guides/EPIC1_HOWTO.md](../guides/EPIC1_HOWTO.md)
