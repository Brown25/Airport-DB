# ADR-0001: PostgreSQL is the only data store

- **Status:** Accepted
- **Date:** 2026-12-08
- **Deciders:** Rory Brown
- **Epic:** 1 to 5

## Context
The data is relational, with integrity rules (foreign keys, CHECK constraints, stored procedures). The existing `airport` schema already works, and every layer we add (Flask, Spring Boot, the Flask side service) must read the same tables.

## Considered options
1. **Keep PostgreSQL.** Pros: constraints and stored procedures already written; one store to back up; transactional integrity. Cons: you operate it yourself on EC2.
2. **Move to MySQL.** Pros: similar features. Cons: rewrites the PL/pgSQL functions for no gain.
3. **Add a document or key-value store.** Pros: flexible schemas. Cons: the domain is relational, and a second store means a second backup and consistency story.

## Decision
Keep PostgreSQL and the `airport` schema for every epic. Nothing else stores application data.

## Consequences
- **Good:** one store to reason about, back up and test against (Testcontainers uses the same engine).
- **Bad:** no managed failover. A single instance is a single point of failure (accepted, see ADR-0006).
- **Follow-ups:** schema moves into Flyway migrations in Epic 5.

## Links
[swebok/02-architecture.md](../swebok/02-architecture.md), [ADR-0006](0006-single-ec2-instance-hosting.md)
