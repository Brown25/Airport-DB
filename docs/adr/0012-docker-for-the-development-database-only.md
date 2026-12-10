# ADR-0012: Docker runs the development database only

- **Status:** Accepted
- **Date:** 2026-12-09
- **Deciders:** Rory Brown
- **Epic:** 1 to 4

## Context
Developing needs the same schema and sample data on any machine. The Mac already runs a Homebrew PostgreSQL on port 5432, and Flask needs fast edit-and-reload with the debugger on.

## Considered options
1. **Homebrew PostgreSQL only.** Pros: no Docker. Cons: setup differs per machine, and the schema and data are loaded by hand.
2. **Everything in Docker Compose (app and database).** Pros: one command, same everywhere. Cons: slower edit loop, debug mode off, harder to attach a debugger.
3. **Database in Docker, Flask on the Mac.** Pros: reproducible schema and sample data, fast Flask reload, and the same setup used later for Spring Boot and Testcontainers. Cons: a few environment variables to set, and two Postgres installs on one machine.

## Decision
Run PostgreSQL 14 in a container on host port 5433 (so it never clashes with Homebrew on 5432) with the schema and sample data loaded from `docker/init/` on first start. Flask, and later Spring Boot, run on the host and connect with `DB_*` environment variables. Production does not use containers (ADR-0006).

## Consequences
- **Good:** `docker compose up -d db` gives a clean, identical database anywhere, and `down -v` resets it.
- **Bad:** you must pass `DB_PORT=5433 DB_USER=postgres DB_PASSWORD=devpass` when running Flask.
- **Follow-ups:** the unused `Dockerfile` and `.dockerignore` stay for now.

## Links
[guides/LOCAL_DATABASES.md](../guides/LOCAL_DATABASES.md) (day-to-day use and interview answers), [docker-compose.yml](../../docker-compose.yml), [ADR-0006](0006-single-ec2-instance-hosting.md)
