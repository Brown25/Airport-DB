# ADR-0004: Flask stays until Epic 3, then becomes a small side service

- **Status:** Accepted
- **Date:** 2026-12-08
- **Deciders:** Rory Brown
- **Epic:** 1 to 5

## Context
The Flask app serves every page through Epic 2. The ATC runway scheduler and the reports already exist in Python against the same schema.

## Considered options
1. **Rewrite everything in Spring Boot and delete Flask.** Pros: one language. Cons: throws away working code and slows the learning path.
2. **Keep Flask as an internal service for ATC and reports.** Pros: reuses working code; only Spring Boot calls it, so login is checked in one place. Cons: two runtimes to deploy and monitor.
3. **Expose Flask publicly next to Spring Boot.** Pros: no proxy code. Cons: two public auth surfaces.

## Decision
Flask serves the pages in Epics 1 and 2. From Epic 3 it moves to `pyservice/`, listens on `127.0.0.1` only, and is called by Spring Boot through a `RestClient` (`/api/atc/...`, `/api/reports/...`). No message queue; calls are synchronous.

## Consequences
- **Good:** no rewrite, and authentication stays in one place.
- **Bad:** two languages on one server, and a 503 path when the side service is down.
- **Follow-ups:** gunicorn and a systemd unit for the side service in Epic 5.

## Links
[ADR-0003](0003-spring-boot-for-the-main-api.md)
