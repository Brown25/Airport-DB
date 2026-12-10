# ADR-0002: All clients use a REST API instead of direct database access

- **Status:** Accepted
- **Date:** 2026-12-08
- **Deciders:** Rory Brown
- **Epic:** 2 to 3

## Context
Today the Flask app and the Swing app both talk to PostgreSQL directly. Validation is duplicated, and the Swing app inserts into `test_event` itself, bypassing the `record_test_event` stored procedure, so its score and technician rules are never enforced (backlog item M-1).

## Considered options
1. **Keep two clients on the database.** Pros: nothing to build. Cons: duplicated rules, the Swing bypass stays, no place for auth.
2. **Force all writes through stored procedures only.** Pros: rules live in one place. Cons: still no auth layer or JSON contract, and logic stays hard to test.
3. **Put a REST API in front of the database.** Pros: one place for rules, auth and error handling; clients stay thin. Cons: one more tier to build, run and test.

## Decision
All reads and writes go through `/api`. The API calls the stored procedures where a rule already lives in the database (for example `record_test_event`).

## Consequences
- **Good:** one place for rules, auth and logging. The Swing bypass disappears when the React technician page replaces the desktop app.
- **Bad:** more moving parts, and every change touches the API contract.
- **Follow-ups:** [ADR-0009](0009-stable-json-url-contract.md) keeps the contract stable across backends.

## Links
[swebok/07-maintenance.md](../swebok/07-maintenance.md) (M-1)
