# Architecture decision records

One short file per decision, in the format of [0000-template.md](0000-template.md): Nygard's Status, Context, Decision and Consequences, plus MADR's Considered options.

ADRs are never edited to change history. To change a decision, write a new ADR and mark the old one `Superseded by ADR-XXXX`.

| ADR | Decision | Status | Date |
|---|---|---|---|
| [0001](0001-postgresql-as-the-only-data-store.md) | PostgreSQL is the only data store | Accepted | 2026-12-08 |
| [0002](0002-rest-api-instead-of-direct-db-access.md) | All clients use a REST API instead of direct database access | Accepted | 2026-12-08 |
| [0003](0003-spring-boot-for-the-main-api.md) | Spring Boot is the main API | Accepted | 2026-12-08 |
| [0004](0004-flask-kept-as-a-side-service.md) | Flask stays until Epic 3, then becomes a small side service | Accepted | 2026-12-08 |
| [0005](0005-jwt-authentication-and-bcrypt-passwords.md) | JWT authentication and BCrypt passwords | Accepted | 2026-12-08 |
| [0006](0006-single-ec2-instance-hosting.md) | Host on one EC2 instance | Accepted | 2026-12-08 |
| [0007](0007-restrict-and-soft-delete-on-history-tables.md) | RESTRICT and soft delete on history tables | Accepted | 2026-12-08 |
| [0008](0008-frontend-built-in-layers-ending-in-react.md) | Build the frontend in layers, ending in React and Material UI | Accepted | 2026-12-08 |
| [0009](0009-stable-json-url-contract.md) | The JSON URLs are a stable contract across backends | Accepted | 2026-12-08 |
| [0010](0010-nav-bar-for-areas-and-tab-row-for-actions.md) | Nav bar for Areas, tab row for Add, Update and Delete | Accepted | 2026-12-09 |
| [0011](0011-gitflow-branching-strategy.md) | GitFlow branching strategy | Accepted | 2026-12-09 |
| [0012](0012-docker-for-the-development-database-only.md) | Docker runs the development database only | Accepted | 2026-12-09 |

ADRs 0001 to 0009 were first written as a list in [swebok/02-architecture.md](../swebok/02-architecture.md#24-architecture-decision-records), and the options sections were added when they were split into files.
