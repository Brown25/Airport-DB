# Airport-DB documentation by SWEBOK knowledge area

Seven separate documents, one per area. They are grounded in the repository as it exists today and mark each item **[Current]** or **[Planned]**.

Target stack (agreed 2026-12-08, see [ROADMAP_EPICS.md](../ROADMAP_EPICS.md)): React (JavaScript) with Vite, Yarn, Material UI and AJAX; a Java 21 Spring Boot REST API with JWT; a small Python/Flask side service for the ATC scheduler and reports; PostgreSQL; one EC2 instance. The Swing desktop app is dropped.

Build order, one epic per layer: HTML + CSS → plain JavaScript + AJAX (on Flask) → Spring Boot REST API → React + MUI → tests and EC2 deploy.

| # | Area | Document | Answers |
|---|---|---|---|
| 1 | Software Requirements | [01-requirements.md](01-requirements.md) | What must the system do, and under what constraints? |
| 2 | Software Architecture | [02-architecture.md](02-architecture.md) | What are the major parts, how they grow epic by epic, and why? (with ADRs) |
| 3 | Software Design | [03-design.md](03-design.md) | Schema, API contract, components, patterns, UI |
| 4 | Software Construction | [04-construction.md](04-construction.md) | Repo layout, coding standards, git workflow, review checklist |
| 5 | Software Testing | [05-testing.md](05-testing.md) | Strategy, levels, priority test cases |
| 6 | Engineering Operations | [06-operations.md](06-operations.md) | Build and deploy, EC2 setup, monitoring, backups, runbook |
| 7 | Software Maintenance | [07-maintenance.md](07-maintenance.md) | Categories, defect backlog mapped to epics, refactor plan |

Backlog: [ROADMAP_EPICS.md](../ROADMAP_EPICS.md) (5 epics, 3 stories each). Older docs: [ARCHITECTURE](../ARCHITECTURE.md), [SYSTEM_DESIGN](../SYSTEM_DESIGN.md), [PROJECT_OVERVIEW](../PROJECT_OVERVIEW.md), updated to match the current setup.
