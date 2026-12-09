# 2. Software Architecture

## 2.1 Current architecture [Current]
Two independent clients share one database. The database is the only integration point.

```mermaid
flowchart LR
    M([Manager]) -->|HTTP :5001| W[manager_app.py<br/>Flask + Jinja2]
    T([Technician]) --> J[AirplaneTestApp.java<br/>Swing]
    W -->|pyodbc / ODBC| D[(PostgreSQL 14<br/>schema: airport)]
    J -->|JDBC| D
```

Style: two-tier client/server with a shared database. Business rules are split across the Flask code, the Java code and PL/pgSQL, and the Swing client bypasses the stored procedures.

Strengths: simple, easy to run locally, transactional integrity from one store.
Weaknesses: duplicated validation, no API, secrets in code, dev server in use, no tests, no deployment story.

## 2.2 Target architecture [Planned]
One browser app for every role, one Spring Boot REST API, one small Python side service and one PostgreSQL database, all on a single EC2 instance.

```mermaid
flowchart TB
    U([Manager / Technician / ATC<br/>browser]) -->|HTTPS| NX[nginx<br/>Let's Encrypt]
    subgraph EC2 instance
      NX --> SB[Spring Boot API<br/>Java 21, JWT, JPA<br/>also serves the React build]
      SB -->|localhost REST<br/>/atc, /reports| PY[Flask side service<br/>gunicorn<br/>ATC scheduler, reports]
      SB --> PG[(PostgreSQL<br/>schema: airport)]
      PY --> PG
    end
```

- **Frontend:** React (JavaScript) with Vite, Yarn and Material UI. AJAX through `fetch()` (axios is optional). In production the React build is copied into Spring Boot's static folder, so one jar serves the pages and `/api`.
- **API:** Spring Boot REST API. It is the only public backend and the only place login and roles are checked.
- **Side service:** Flask keeps the ATC runway scheduler and reports. It listens on localhost only, and only Spring Boot calls it.
- **Data:** PostgreSQL with the existing `airport` schema, versioned with Flyway.

Why so small: the domain is small and the goal is to learn each layer well. One process per language, one database, one server. Split further only when there is a real reason.

## 2.3 Architecture by epic
Each epic adds one technology on top of a working app.

| Epic | Browser | Backend | Hosting |
|---|---|---|---|
| 1 HTML + CSS | Jinja pages with a shared layout and stylesheet | Flask + PostgreSQL (as today) | Local |
| 2 Plain JS + AJAX | Same pages plus `app.js` and `api.js` calling JSON routes | Flask with `/api/...` JSON routes | Local |
| 3 Spring Boot | Same plain-JS pages, `api.js` pointed at Spring Boot | Spring Boot REST API + JWT. Flask moves to `pyservice/` as the side service | Local |
| 4 React | React + Vite + MUI, Vite proxies `/api` in dev. Swing app removed | Spring Boot + Flask side service (no API changes) | Local |
| 5 Tests + EC2 | React build served by Spring Boot | Same, plus Flyway | One EC2 instance behind nginx |

## 2.4 Architecture decision records
### ADR-001: Keep PostgreSQL as the only data store
- Context: data is relational with integrity rules. Decision: keep PostgreSQL and the existing `airport` schema for every epic, installed on the EC2 instance. Consequence: one store to back up and reason about. No second database.

### ADR-002: Introduce a REST API instead of direct DB access from clients
- Context: validation is duplicated and the Swing app bypasses rules. Decision: all reads and writes go through `/api`. Consequence: one place for rules, auth and audit. Clients become thin.

### ADR-003: Spring Boot for the main API
- Decision: Java 21 with Spring Boot 4.1, Spring Web, Spring Data JPA, Validation and Spring Security. Rationale: reuses the existing Java skill set and matches the target role. It arrives in Epic 3, after the API shape is proven in Flask.

### ADR-004: Keep Python as a small Flask side service
- Context: the ATC scheduler and reports are already written in Python against the same schema. Decision: from Epic 3, Flask becomes an internal service in `pyservice/`, bound to localhost and called only by Spring Boot through a RestClient (`/api/atc/...`, `/api/reports/...`). Consequence: login is checked in one place. No message queue: calls are synchronous and simple.

### ADR-005: Authentication with JWT, passwords with BCrypt
- Decision: `POST /api/auth/login` returns a JWT. A Spring Security filter checks it on every call. Roles are Manager, Technician and ATC. Replace SHA-256 with BCrypt and re-hash each user at next login. Separate login id from SSN (planned).

### ADR-006: Host on one EC2 instance
- Decision: Amazon Linux with Java 21 (Corretto), Python 3 and PostgreSQL on one instance. Spring Boot and Flask (gunicorn) run as systemd services. nginx terminates HTTPS. Secrets come from environment variables. Rationale: cheapest and simplest setup that still teaches Linux hosting. Consequence: no automatic failover. Backups are a nightly `pg_dump`.

### ADR-007: Replace `ON DELETE CASCADE` on history tables with `RESTRICT` plus soft delete
- Rationale: FAA test history must survive. See Maintenance backlog item M-4.

### ADR-008: Build the frontend in layers, ending in React + MUI
- Decision: HTML/CSS (Epic 1), then plain JS with AJAX (Epic 2), then React with Vite, Yarn and Material UI (Epic 4). JavaScript, not TypeScript, for now. The Swing desktop app is dropped once technicians have a web page. Rationale: each step teaches one thing on a working app.

### ADR-009: The JSON URLs are a stable contract across backends
- Decision: the URLs and JSON shapes built in Flask in Epic 2 are kept exactly by Spring Boot in Epic 3 and reused by React in Epic 4. The base URL lives in one setting (`api.js`). Consequence: switching backends needs no page rewrite.

## 2.5 Quality attribute strategy
| Attribute | Tactic |
|---|---|
| Security | JWT, role checks, BCrypt, secrets in environment variables, HTTPS through nginx, only nginx's port open, Flask bound to localhost |
| Reliability | systemd restarts, health endpoint, nightly `pg_dump`, Flyway migrations |
| Maintainability | Layered modules, one API contract, tests per layer, ADRs |
| Observability | Logs in journald, `/api/health` |
| Cost | One small EC2 instance, no managed services |

## 2.6 Migration path
1. Epic 1: shared layout, nav and styling on the Flask pages.
2. Epic 2: JSON routes in Flask and plain-JS pages using `fetch()`.
3. Epic 3: Spring Boot API with the same URLs, JWT login and BCrypt. Flask becomes the side service.
4. Epic 4: React + MUI frontend, Technician and ATC pages. Remove the Swing app.
5. Epic 5: Flyway, tests, one deployable jar, EC2 with nginx and HTTPS, backups.
Fix the known defects (Maintenance backlog) along the way, each with a test.
