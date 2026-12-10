# AirportDB Technical Specification (TSD)

The developer's execution view: stack, components, endpoints, schemas, testing and deployment. It links to [swebok/](swebok/README.md) for the detail already written there instead of copying it. Product intent is in [prd.md](prd.md). Decisions and their trade-offs are in [adr/](adr/README.md). The class diagram is [diagrams/airportdb-class-model.drawio](diagrams/airportdb-class-model.drawio) (page 1 today, page 2 target).

## 1. Stack by epic
| Layer | Epics 1 and 2 | Epic 3 | Epic 4 | Epic 5 |
|---|---|---|---|---|
| Frontend | Jinja + CSS, then plain JS (`fetch`) | same | React, Vite, Yarn, MUI | same |
| API | Flask pages, then Flask JSON routes | Spring Boot (Java 21, Maven) | same | same |
| Side service | none | Flask, localhost only (ATC, reports) | same | gunicorn + systemd |
| Database | PostgreSQL 14, schema `airport`, in Docker for dev (ADR-0012) | same | same | PostgreSQL on the EC2 host |
| Auth | Flask session (managers) | JWT + BCrypt (ADR-0005) | same | same |
| Tests | manual | JUnit, MockMvc | Vitest | pytest, Testcontainers, CI |

## 2. Components
See the class diagram for every class, endpoint and table. Responsibilities:
- **Frontend**: renders pages and calls the API. Holds no business rules.
- **API (`/api`)**: authentication, role checks, validation, error mapping, transactions. Calls stored procedures where a rule already lives in the database (`record_test_event`, `add_new_airplane`, `raise_salary`).
- **Flask side service (`pyservice/`)**: ATC slot scheduling (`schedule_runway_slot`) and read-only reports. Reachable only from Spring Boot (ADR-0004).
- **Database**: the source of truth and the owner of integrity rules.

## 3. Database
Schema, constraints and the planned changes (RESTRICT, `active` flag, separate login id) are in [swebok/03-design.md](swebok/03-design.md#31-database-design-current). Tables: `employee`, `manager`, `technician`, `atc`, `airplane_model`, `airplane`, `expert`, `faa_test`, `test_event`, plus `runway_slot` and the view `airworthiness_status` for ATC. From Epic 5 the schema is managed by Flyway migrations (`V1__baseline.sql`, `V2__restrict_history.sql`, and so on). Dev data: `docker/init/02-sample-data.sql`.

## 4. API
Base path `/api`, JSON, `Authorization: Bearer <jwt>`. The endpoint table is in [swebok/03-design.md](swebok/03-design.md#32-api-contract-planned) and is the single source. The contract is frozen at the end of Epic 2 and kept by Spring Boot (ADR-0009). Rules that apply to all endpoints:

| Topic | Rule |
|---|---|
| Naming | Plural nouns, kebab-case paths (`/faa-tests`), camelCase JSON fields |
| Status codes | 200 OK, 201 created, 204 deleted, 400 validation, 401 missing or expired token, 403 wrong role, 404 not found, 409 conflict (duplicate, or delete blocked by history), 503 side service down |
| Errors | One shape from one global handler, RFC 7807 problem JSON: `{"type", "title", "status", "detail"}` |
| Dates | ISO 8601 (`2026-11-29`) |
| Pagination | Not at first. Add `?page=&size=` when a list passes 1,000 rows |
| Validation | Server-side always. Browser `required` is only a convenience |

## 5. Security
- Passwords: BCrypt. Legacy SHA-256 hashes are re-hashed at the next successful login (ADR-0005).
- JWT: signed with a key from the environment, short expiry (15 to 60 minutes), the role in a claim. Token storage in the browser is **open**: memory (safer from XSS, lost on refresh) versus an HttpOnly cookie (survives refresh, needs CSRF protection). Decide in Epic 3 and record as an ADR.
- Secrets (`DB_PASSWORD`, `JWT_SECRET`) come from environment variables or a root-only env file. Never committed.
- Roles are enforced in the API (Spring Security), not hidden in the UI.
- SSN: stored as text, masked in logs and UI where practical.
- Only nginx is public in production; Spring Boot and Flask listen on localhost.

## 6. Configuration
| Variable | Used by | Default (dev) |
|---|---|---|
| `DB_HOST`, `DB_PORT`, `DB_NAME` | Flask, Spring Boot | localhost, 5433, airport |
| `DB_USER`, `DB_PASSWORD` | Flask, Spring Boot | postgres, devpass |
| `APP_HOST`, `APP_PORT`, `APP_DEBUG` | Flask | 127.0.0.1, 5001, 1 |
| `JWT_SECRET`, `JWT_TTL_MINUTES` | Spring Boot | none, must be set |
| `API_BASE` | frontend (`api.js`) | `/api` |

## 7. Testing
The full plan and the priority tests (T1 to T8) are in [swebok/05-testing.md](swebok/05-testing.md). Summary:
| Level | Tool | Covers |
|---|---|---|
| Manual acceptance | browser + each story's Confirmation list | Epics 1 and 2 |
| API contract | `curl` scripts, then MockMvc | Every endpoint, status codes |
| Service unit | JUnit, pytest | Validation, role rules, raise calculation |
| Integration | Testcontainers (PostgreSQL) | Stored procedures, RESTRICT, ATC view |
| Frontend | Vitest | Forms, API client, role-based menu |
| CI gate | GitHub Actions | All of the above on every PR, coverage at least 70% on services |

## 8. Build, run and deploy
- **Local dev (Epics 1 and 2):** `docker compose up -d db`, then Flask with the `DB_*` variables, see [guides/EPIC1_HOWTO.md](guides/EPIC1_HOWTO.md).
- **Branching and release:** GitFlow (ADR-0011). A feature branch merges to `develop` with `--no-ff`. Each epic ends with `release/x.y.z`, merged to `main` and tagged.
- **CI/CD (Epic 5):** GitHub Actions builds, tests and packages on every PR. A merge to `main` deploys.
- **Production (ADR-0006):** one EC2 instance. nginx (HTTPS, Let's Encrypt) in front of Spring Boot (systemd) and the React build; Flask under gunicorn and systemd on `127.0.0.1`; PostgreSQL on localhost. Details: [swebok/06-operations.md](swebok/06-operations.md).
- **Backup and restore:** nightly `pg_dump`, target RPO 24 hours, restore rehearsed once.
- **Observability:** journald logs, `GET /api/health`, Spring Actuator.

## 9. Open items
- Token storage choice (section 5).
- Confirm the Spring Boot version at project generation.
- Replace SSN as login id (planned, tracked in [swebok/07-maintenance.md](swebok/07-maintenance.md)).
