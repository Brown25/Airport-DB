# ADR-0003: Spring Boot is the main API

- **Status:** Accepted
- **Date:** 2026-12-08
- **Deciders:** Rory Brown
- **Epic:** 3

## Context
The first JSON routes are built in Flask in Epic 2 to prove the contract. The goal is a backend software engineering role, and Java is the existing skill set. The version (the design docs say Spring Boot 4.1) is confirmed when the project is generated.

## Considered options
1. **Stay on Flask.** Pros: already working, least effort. Cons: no new skills, and the target role stack is Java-heavy.
2. **Spring Boot (Java 21).** Pros: matches the target role, mature ecosystem (JPA, Security, Validation, Actuator), strong testing support (MockMvc, Testcontainers). Cons: more boilerplate and a bigger learning curve.
3. **FastAPI or Node/Express.** Pros: fast to write. Cons: neither is the stack being practised.

## Decision
Build the main API in Java 21 with Spring Boot, using Spring Web, Data JPA, Validation, Security and Actuator. It arrives in Epic 3, after the API shape is proven in Flask.

## Consequences
- **Good:** the JSON contract is already proven, so the port is mechanical, one resource at a time.
- **Bad:** two backends run side by side during Epic 3 (see ADR-0004).
- **Follow-ups:** the `backend/` project, Maven build, Flyway.

## Links
[ADR-0004](0004-flask-kept-as-a-side-service.md), [ADR-0009](0009-stable-json-url-contract.md)
