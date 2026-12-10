# ADR-0006: Host on one EC2 instance

- **Status:** Accepted
- **Date:** 2026-12-08
- **Deciders:** Rory Brown
- **Epic:** 5

## Context
The goal is to learn Linux hosting and ship a live demo cheaply. Traffic will be tiny, and downtime of a few minutes is acceptable.

## Considered options
1. **One EC2 instance (Amazon Linux) with Java, Python and PostgreSQL.** Pros: cheapest, simplest, teaches systemd and nginx. Cons: no failover, and you own backups and patching.
2. **ECS/Fargate plus RDS.** Pros: managed scaling and backups. Cons: more services, more cost, more concepts than the learning goal needs.
3. **A PaaS (Render, Fly.io).** Pros: fastest deploy. Cons: hides the Linux and networking lessons.

## Decision
Run everything on one EC2 instance: Spring Boot and Flask (gunicorn) as systemd services, PostgreSQL on localhost, nginx with a Let's Encrypt certificate in front. Secrets come from environment files. No load balancer, RDS, S3 or queues.

## Consequences
- **Good:** cheap and fully understood end to end.
- **Bad:** single point of failure. Recovery is a rebuild from `deploy/` plus a `pg_dump` restore (target RPO 24 hours).
- **Follow-ups:** later, move to RDS by changing the `DB_*` variables only (no code change).

## Links
[swebok/06-operations.md](../swebok/06-operations.md), [ADR-0012](0012-docker-for-the-development-database-only.md)
