# 5. Software Testing

Current state: **no automated tests exist.** Everything below is the plan. Most tests land in Epic 5, but each defect fix along the way adds its regression test.

## 5.1 Strategy
Test pyramid: many fast unit tests, fewer integration tests against a real PostgreSQL, a small number of end-to-end tests, and manual acceptance. Risk first: the rules that protect FAA test integrity and the airworthiness rule for ATC get tested first.

```mermaid
flowchart BT
  U[Unit tests - many, ms] --> I[Integration tests - real PostgreSQL] --> S[System/E2E - local stack] --> A[UAT - manual checklist]
```

## 5.2 Levels
| Level | Scope | Tools | Examples |
|---|---|---|---|
| Unit (API) | One class | JUnit 5, Mockito | `TestEventService` rejects score > max. Password check verifies BCrypt and migrates legacy SHA-256 hashes. `JwtService` rejects an expired token. |
| Unit (side service) | One function | pytest | Airworthiness rule: 70 of 100 clears, 69 does not. Report queries return the right pass rates. |
| Unit (frontend) | One component | Vitest, React Testing Library | Login page stores the token. Employees page fills the form when a row is clicked. A 401 sends the user to login. |
| Database | Schema and PL/pgSQL | pytest with a throwaway DB | `record_test_event` rejects non-technician. `schedule_runway_slot` rejects an uncleared airplane and a double-booked runway. FK restrict blocks airplane delete with history. |
| Integration | Controller plus real DB | Spring Boot Test, MockMvc, Testcontainers PostgreSQL | POST /api/test-events persists a row. Technician token on /api/employees returns 403. ATC call reaches the side service and returns its result. |
| System/E2E | Whole stack | Playwright (later) | Technician logs in, records test, manager sees it in results. ATC schedules a cleared airplane. |
| Security | Auth and input handling | OWASP ZAP baseline, `pip-audit`, `yarn audit`, OWASP dependency-check, manual checks | Side service port not reachable from outside the instance. SQL injection strings are inert. |
| Performance | Key queries | `EXPLAIN ANALYZE` | Results list with 1M events under 500 ms using indexes. |
| UAT | Requirements | Manual checklist | Each acceptance criterion in the SRS, at the end of each epic. |

## 5.3 Priority test cases (first 14)
| # | Case | Level | Expected |
|---|---|---|---|
| T1 | Score = max | unit/DB | accepted |
| T2 | Score = max + 1 | unit/DB | rejected |
| T3 | Negative score | DB | rejected by CHECK |
| T4 | Non-technician records test | unit/DB | rejected |
| T5 | Unknown airplane | integration | 404, nothing stored |
| T6 | Duplicate event (same natural key) | integration | 409 |
| T7 | SSN `012345678` round-trips | unit | leading zero preserved (regression for the Java int bug) |
| T8 | Delete airplane that has events | integration | blocked with message |
| T9 | Login, wrong password | integration | 401, generic message |
| T10 | Technician token on `/api/employees` | integration | 403 |
| T11 | Role change leaves exactly one role row | integration | one row |
| T12 | Salary raise 0.1 percent keeps NUMERIC precision | integration | exact |
| T13 | ATC schedules airplane whose latest test scored 69 of 100 | DB/unit | rejected |
| T14 | Same JSON for `GET /api/employees` from Flask (Epic 2) and Spring Boot (Epic 3) | contract | identical shape |

## 5.4 Regression tests for known defects
Each defect in the Maintenance backlog gets a failing test before the fix: Swing bypass of `record_test_event` (M-1, closed by the React Technician page going through the API), SSN as int (M-2), empty model list on airplane delete page (M-3), cascade deletes (M-4).

## 5.5 Test data
Fixtures built by code (builders), never real PII. A seed script for demos creates one manager, two technicians, one ATC controller, two models, three airplanes (one failing its latest test), three tests and a few runway slots (`atc_sample_data.sql` is a starting point).

## 5.6 Entry and exit criteria
Entry: build compiles, migrations apply on an empty DB. Exit for a release: all tests green, coverage at least 70% on service code, no open critical or high defects, UAT checklist signed off.

## 5.7 Defect process
Log in GitHub Issues with severity (critical, high, medium, low), steps, expected and actual result. Critical and high block a release.

## 5.8 CI integration
GitHub Actions on every push and pull request: `./mvnw verify` (JUnit, MockMvc, Testcontainers), `pytest` for the side service, `yarn test` and `yarn build` for the frontend, plus dependency audits. E2E before each release.
