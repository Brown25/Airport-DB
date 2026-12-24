# ADR-0007: RESTRICT and soft delete on history tables

- **Status:** Accepted
- **Date:** 2026-12-08
- **Deciders:** Rory Brown
- **Epic:** 3 and 5

## Context
Every foreign key is `ON DELETE CASCADE`, so deleting an airplane, test or employee silently erases FAA test history (backlog item M-4). Compliance needs that history kept.

## Considered options
1. **Keep CASCADE.** Pros: no change. Cons: data loss, no audit trail.
2. **RESTRICT on history tables, plus an `active` flag for soft delete.** Pros: history survives, the user is told why a delete is blocked. Cons: more states to handle in the UI and queries.
3. **Archive tables.** Pros: full history. Cons: a bigger schema and more code than this project needs.

## Decision
Use `ON DELETE RESTRICT` on `test_event` and `runway_slot`, add an `active` flag for soft delete, and show how many dependent rows block a delete.

## Consequences
- **Good:** test history cannot disappear by accident.
- **Bad:** a delete can now fail, so the API needs a clear 409 message and the UI a confirm dialog.
- **Follow-ups:** a Flyway migration and a regression test (priority test T8).

## Links
[swebok/07-maintenance.md](../swebok/07-maintenance.md) (M-4), [swebok/05-testing.md](../swebok/05-testing.md)
