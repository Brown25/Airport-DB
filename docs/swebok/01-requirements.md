# 1. Software Requirements (SRS)

Status legend: **[Current]** exists in the repo today. **[Planned]** is the target state, with the epic it lands in (see [ROADMAP_EPICS.md](../ROADMAP_EPICS.md)).

## 1.1 Purpose and scope
AirportDB manages an airport's employees, airplane models, airplanes, FAA airworthiness tests and the runway schedule. Today managers use a Flask web app and technicians use a Java Swing desktop app, both on one PostgreSQL database. The target is one web app for every role (Manager, Technician, ATC), built in layers: HTML/CSS, then plain JavaScript with AJAX, then a Spring Boot REST API with JWT, then React with Material UI, all hosted on one EC2 instance. A small Python/Flask side service keeps the ATC scheduler and reports.

## 1.2 Stakeholders
| Stakeholder | Need |
|---|---|
| Manager | Maintain employees, salaries, expertise, models, airplanes, FAA test definitions. View all test results and reports. |
| Technician | Log in and record a test quickly and correctly, from a browser. |
| ATC controller | Schedule takeoffs and landings only for airworthy airplanes. |
| Compliance / auditor | Test history must be complete, trustworthy and never silently lost. |
| Developer (owner) | Learn each layer of a modern stack on a working app that stays simple to run and deploy. |

## 1.3 Functional requirements
| ID | Requirement | Status |
|---|---|---|
| FR-1 | A manager logs in with SSN and password. Only managers may use the web app. | Current |
| FR-2 | A manager adds, updates (partial) and deletes employees and assigns one role: Manager, Technician or ATC. | Current |
| FR-3 | A manager applies a percentage raise to all salaries. | Current |
| FR-4 | A manager adds or removes a technician's expertise on an airplane model. | Current |
| FR-5 | A manager manages airplane models, airplanes and FAA test definitions. | Current (airplane delete page is broken, see Maintenance) |
| FR-6 | A manager views all recorded tests. | Current |
| FR-7 | A technician logs in with SSN and password. | Current (Swing app). Planned: web login, Epic 3 and 4 |
| FR-8 | A technician records a test event: airplane, FAA test, duration, score. | Current (Swing app). Planned: React Technician page, Epic 4 |
| FR-9 | A test score must be between 0 and the test's max score, and only technicians may record tests. | Current in `record_test_event`, but **not enforced** because the Swing app bypasses it. Planned: the web page always goes through the procedure, Epic 4 |
| FR-10 | Role disjointness: an employee has at most one role. | Partial (web app only) |
| FR-11 | A technician can only be given expertise if they are a technician. | Not met (FK points to `employee`) |
| FR-12 | Test date can be chosen, not only today. | Planned |
| FR-13 | Failing tests are visible: a test scoring under 70% of max is flagged in results and reports, and the airplane drops off the ATC schedulable list. | Planned (Reports and ATC pages, Epic 4) |
| FR-14 | A REST API under `/api` exposes the same operations, protected by JWT, with roles Manager, Technician and ATC. | Planned (JSON routes in Flask, Epic 2. Spring Boot with JWT, Epic 3) |
| FR-15 | An ATC controller logs in and schedules or reschedules takeoffs and landings. An airplane is schedulable only if its latest airworthiness test scored at least 70% of that test's max score. | Planned (Flask side service, Epic 3. React ATC page, Epic 4). A draft exists in project files `atc-scheduler/`, not in the repo |
| FR-16 | A manager sees reports: test pass rates per model and technician activity. | Planned (Flask side service, Epic 4) |
| FR-17 | Pages update without a full reload: live search, column sort, add, save and delete via AJAX. | Planned (Epic 2, then React in Epic 4) |

## 1.4 Non-functional requirements
| ID | Category | Requirement | Status |
|---|---|---|---|
| NFR-1 | Security | Passwords hashed with BCrypt, re-hashed from SHA-256 at next login. | Not met (unsalted SHA-256). Planned Epic 3 |
| NFR-2 | Security | No credentials or secrets in source control. DB password and JWT key come from environment variables. | Not met (DB user in code, `password.py`) |
| NFR-3 | Security | SSN is sensitive: store as text, mask in UI and logs, use a separate login id. | Partial |
| NFR-4 | Integrity | Test history is retained. Deleting a parent must not silently delete tests. | Not met (`ON DELETE CASCADE`) |
| NFR-5 | Reliability | DB errors are handled and shown as user-friendly messages. One global error handler in the API. | Not met. Planned Epic 3 |
| NFR-6 | Performance | Typical page or API response under 500 ms for up to 10k airplanes and 1M test events. | Untested |
| NFR-7 | Maintainability | Automated tests: JUnit/MockMvc, pytest and Vitest. Minimum 70% coverage on service code. | Not met (no tests). Planned Epic 5 |
| NFR-8 | Portability | Runs locally from a short README quick start: Postgres, Spring Boot, the Flask side service and `yarn dev`. | Planned |
| NFR-9 | Availability | Single EC2 instance, best effort. Services restart automatically under systemd. Nightly database backup. | Planned Epic 5 |
| NFR-10 | Observability | Logs in journald, a health endpoint (`/api/health`) for the API. | Planned Epic 3 and 5 |
| NFR-11 | Security | HTTPS only in production, through nginx with a Let's Encrypt certificate. Only nginx is reachable from outside. | Planned Epic 5 |
| NFR-12 | Simplicity | One EC2 instance and one PostgreSQL database. No containers, queues or extra AWS services. | Planned Epic 5 |

## 1.5 User stories
1. As a manager, I want to add a technician and assign their airplane-model expertise, so that tests are only done by qualified people.
2. As a manager, I want to give everyone a 3% raise in one action, so that annual reviews are fast.
3. As a manager, I want a warning before deleting an airplane that has test history, so that I never lose compliance records.
4. As a technician, I want to pick an airplane and test in a web page and submit a score, so that results are recorded the same shift without a desktop app.
5. As a technician, I want an error when my score exceeds the test maximum, so that typos do not reach the record.
6. As a manager, I want failing tests flagged in reports, so that I can ground the airplane.
7. As an ATC controller, I want to see only airworthy airplanes when I schedule a runway slot, so that an unsafe airplane is never scheduled.
8. As a developer, I want every change tested automatically, so that I can refactor safely.

## 1.6 Use cases
**UC-1 Record airworthiness test** (actor: Technician)
- Precondition: technician is logged in. Airplane and FAA test exist.
- Main flow: choose airplane, choose test, enter duration and score, submit. The API calls `record_test_event`, which validates the score against `max_score` and stores the event. The page confirms.
- Alternate: score out of range, system rejects with a clear message. Not a technician, system rejects (403).
- Postcondition: one `test_event` row exists.

**UC-2 Manage employee** (actor: Manager)
- Main flow: open employees, click a row to fill the form, add, save or delete. Partial updates change only filled fields. Role is set to exactly one.
- Alternate: SSN already exists, no insert. Delete of an employee with test history, system warns (planned).

**UC-3 Review test results** (actor: Manager) — open results page, see all events. Planned: filter by airplane, test, date and technician.

**UC-4 Schedule runway slot** (actor: ATC controller)
- Main flow: open the ATC page, choose an airworthy airplane, operation (Takeoff or Landing), runway and time, submit.
- Alternate: airplane not airworthy, or runway already booked at that time, system rejects with a clear message.

## 1.7 Acceptance criteria (examples)
- Given a test with max score 100, when a technician submits 101, then the request is rejected and nothing is stored.
- Given an airplane with test events, when a manager deletes it, then the system refuses (or archives) and shows how many events depend on it.
- Given a wrong password for any role, then login fails with a generic message and no information about whether the SSN exists.
- Given an airplane whose latest test scored 69 of 100, when an ATC controller tries to schedule it, then the request is rejected.
- Given a valid Technician JWT, when it calls a Manager endpoint, then the API returns 403.

## 1.8 Constraints and assumptions
- Stack: React (JavaScript) with Vite, Yarn, Material UI and AJAX (`fetch`); Java 21 with Spring Boot REST API and JWT; a small Python/Flask side service; PostgreSQL; one EC2 instance. The Swing app is dropped in Epic 4.
- Build order: HTML/CSS (Epic 1), plain JS with AJAX on Flask (Epic 2), Spring Boot (Epic 3), React (Epic 4), tests and EC2 deploy (Epic 5).
- The JSON URLs defined in Epic 2 (`/api/employees` and so on) are a fixed contract. Spring Boot keeps them, so the frontend switches backends without a rewrite.
- `create_database.sql` must stay schema-only (no data) until it moves into Flyway in Epic 5.
- Assumes a single airport, English UI, no real PII in the demo database.
