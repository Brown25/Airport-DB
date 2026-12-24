# 7. Software Maintenance

## 7.1 Maintenance categories
| Type | Meaning | Airport-DB examples |
|---|---|---|
| Corrective | Fix defects | M-1 to M-9 below |
| Adaptive | Adjust to environment changes | Move from local Homebrew and ODBC to one EC2 instance. Move the API from Flask to Spring Boot. Upgrade Python, Java and PostgreSQL versions. |
| Perfective | Improve or extend | Shared layout and styling, AJAX pages, REST API, React + MUI UI, ATC scheduler, reports, date field, filters |
| Preventive | Reduce future risk | Add tests, remove duplication, introduce Flyway migrations, dependency updates, drop the Swing app |

## 7.2 Backlog from the code review
Severity: H high, M medium, L low. Source: review of the repo as of the single commit on GitHub. The Epic column says where each item is fixed at the latest.

| ID | Type | Sev | Finding | Fix | Epic |
|---|---|---|---|---|---|
| M-1 | Corrective | H | Java app inserts into `test_event` directly, bypassing `record_test_event`. Score above max and non-technician rules are not enforced there. | The React Technician page records tests through the API, which calls the procedure. Delete the Swing app. Optionally also move the rule into a trigger. | 4 |
| M-2 | Corrective | H | Technician SSN is parsed with `Integer.parseInt` and stored as `int`, so leading zeros are lost and the insert targets a CHAR(9) column with the wrong value. | Keep the SSN as a string end to end in the API and React. Removed with the Swing app. Add regression test T7. | 3 and 4 |
| M-3 | Corrective | M | Airplane delete page renders no model list (`models` not passed in `airplane_delete`). Also the update form needs it. | Pass `models` in that route. | 1 |
| M-4 | Preventive | H | Every FK is `ON DELETE CASCADE`, so deleting an airplane, test or employee erases FAA test history. | `RESTRICT` on `test_event` and `runway_slot`, soft delete, confirm dialog with dependent counts. | 3 and 5 |
| M-5 | Corrective | H | Passwords are unsalted SHA-256, and a helper script with a hard-coded password is committed. | BCrypt in Spring Security, re-hash at login, delete `password.py`. | 3 |
| M-6 | Corrective | H | DB user name is hard-coded in both apps. Treat anything committed as exposed. | Environment variables, rotate credentials. | 1 |
| M-8 | Corrective | M | `get_employees` closes `cnxn` in `finally` even when `connect` failed, causing a second error. Most routes lack error handling and rollback. | Context managers, handled errors, rollback in Flask. Global error handler in Spring Boot. | 2 and 3 |
| M-9 | Corrective | M | `expert` references `employee`, so non-technicians can have expertise. Role disjointness is not enforced in the schema. | FK to `technician`, trigger or role column. | 3 |
| M-10 | Perfective | L | Test date is always today. | Add date field. | 4 |
| M-11 | Preventive | M | No automated tests. | Implement the Testing plan. | 5 |
| M-12 | Preventive | M | Flask runs with `debug=True` and a random `SECRET_KEY` per start. | gunicorn for the side service, key from environment. | 3 and 5 |
| M-13 | Preventive | L | No connection pooling, duplicated connect code, a committed JDBC jar and a stale doc reference (`output.txt`). | Pool (HikariCP in Spring Boot), helper module in Flask, delete the jar with the Swing app, remove the `output.txt` reference. | 3 and 4 |

Each item should become a GitHub Issue with the type label, severity and epic, and be linked from its fixing pull request.

## 7.3 Refactoring plan
```mermaid
gantt
  dateFormat  YYYY-MM-DD
  title Suggested order (relative weeks)
  section Epic 1 HTML + CSS
  Layout, nav, styling + quick fixes M-3, M-6 :a1, 2026-12-08, 7d
  section Epic 2 Plain JS + AJAX
  JSON routes in Flask, fetch pages, api.js :b1, after a1, 14d
  section Epic 3 Spring Boot
  REST API, same URLs, JWT, BCrypt :c1, after b1, 21d
  Flask becomes side service (ATC, reports) :c2, after c1, 7d
  section Epic 4 React
  React + Vite + MUI pages, drop Swing app :d1, after c2, 21d
  section Epic 5 Tests + EC2
  Flyway, tests, one jar :e1, after d1, 14d
  EC2, nginx, HTTPS, backups :e2, after e1, 7d
```
Principle: add tests before changing behaviour, change one thing per pull request, keep the old pages working until the replacement passes the same acceptance tests (strangler approach). The stable API URLs (ADR-009) make each backend or frontend swap a small step.

## 7.4 Change management
- Every change starts as an issue, goes through a PR, and updates docs or ADRs when design changes.
- Database changes only through migrations (Flyway from Epic 5).
- The `/api` URLs and JSON shapes are a contract. A breaking change needs a new version path (`/api/v2`).

## 7.5 Technical debt register
Track debt items (M-4, M-5, M-11, M-13) with an interest note ("blocks EC2 deployment", "security risk"). Review monthly and reserve about 20% of effort for debt.

## 7.6 Dependency and platform upkeep
Dependabot weekly for Maven, pip and Yarn. Upgrade Java LTS, Spring Boot, Python and PostgreSQL on a schedule, run the full suite on each upgrade, patch the EC2 instance monthly, keep a changelog.

## 7.7 Documentation upkeep
These seven documents are living. Each pull request that changes behaviour updates the relevant one. Mark items **[Current]** or **[Planned]** and move them as work lands, epic by epic.
