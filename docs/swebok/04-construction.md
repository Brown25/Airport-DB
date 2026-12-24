# 4. Software Construction

## 4.1 Repository layout
**Current:** flat files at the repo root (`manager_app.py`, `AirplaneTestApp.java`, `create_database.sql`) plus `templates/` and `static/style.css`.

**Planned (after Epic 5):**
```
airport-db/
├── backend/                Spring Boot API (Maven), Flyway migrations in src/main/resources/db/migration
├── pyservice/              Flask side service: ATC scheduler and reports
├── frontend/               React + Vite + MUI (Yarn)
├── deploy/                 systemd units, nginx config, backup script
├── docs/swebok/            these documents
└── .github/workflows/
```
During Epics 1 and 2 the Flask app stays at the root with `templates/` and `static/`. The Swing app and its JDBC jar are deleted in Epic 4.

## 4.2 Coding standards
**Java:** Java 21, Google Java Style, constructor injection, no business logic in controllers, `Optional` over null returns, checked exceptions wrapped in domain exceptions. Formatter and linter: Spotless plus Checkstyle.
**Python:** PEP 8, type hints, `ruff` and `black`, `pytest`. Use `with` for connections. No bare `except`.
**JavaScript and React:** plain JavaScript (no TypeScript for now), ESLint and Prettier, function components and hooks, all HTTP through one API helper (`api.js`, later `src/api/client.js`), no `fetch()` calls scattered in components.
**HTML and CSS:** one shared stylesheet and layout, semantic elements, labelled form fields.
**SQL:** lower_snake_case, every migration is forward-only and idempotent where possible, constraints named explicitly.
**General:** parameterised queries only, no secrets in code, no commented-out code, functions short and named for intent.

## 4.3 Configuration and secrets
Read all configuration from environment variables (12-factor). Local: `.env` (git-ignored) with an `.env.example` committed. On EC2: an environment file readable only by the service user, loaded by each systemd unit. Settings include the DB URL and password, the JWT signing key and the side service URL. Remove `password.py` and the hard-coded DB user from source, and rotate any credential that was ever committed.

## 4.4 Version control workflow
- GitFlow (see [ADR-0011](../adr/0011-gitflow-branching-strategy.md)): `main` (releases), `develop`, `feature/<story>`, `release/x.y.z`, `hotfix/*`. One feature branch per story.
- `main` is protected: pull request required, CI green, one review (self-review checklist for a solo project).
- Conventional Commits: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`.
- Squash merge. Tag a release at the end of each epic (`v0.1.0` after Epic 1, and so on).

## 4.5 Pull request template
```
## What and why
## How to test
## Checklist
- [ ] Tests added or updated
- [ ] No secrets or PII
- [ ] Docs/ADR updated if behaviour or design changed
- [ ] API URLs and JSON shapes unchanged, or the change is agreed
- [ ] Migration is backward compatible
```

## 4.6 Code review checklist
**Correctness:** requirements met, edge cases (empty input, leading-zero SSN, duplicates), transactions correct.
**Security:** input validated, parameterised SQL, role check on every endpoint, no secrets, BCrypt for passwords.
**Design:** single responsibility, no duplicated rules, DTOs separate from entities, rules stay in the API or the database, not the browser.
**Tests:** new behaviour covered, tests fail without the change.
**Operability:** logs useful and free of PII, errors handled, config externalised.
**Readability:** names, size of functions, comments explain why.

## 4.7 Debugging and integration practice
Reproduce with a failing test first. Use the browser dev tools Network tab to check each AJAX call and its JSON. Log a request id per call in Spring Boot. Integrate continuously: every merge to `main` builds and tests all three parts.

## 4.8 Local development
**[Current]** Follow the README quick start (Homebrew Postgres, ODBC driver, venv), then run `manager_app.py` (port 5001).
**[Planned]** Homebrew PostgreSQL, then in three terminals: `./mvnw spring-boot:run` in `backend/`, `flask run` (localhost only) in `pyservice/`, and `yarn dev` in `frontend/`, which proxies `/api` to Spring Boot. No Docker needed.
