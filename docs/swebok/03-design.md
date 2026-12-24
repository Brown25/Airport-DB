# 3. Software Design

## 3.1 Database design [Current]
Nine tables in schema `airport`: `employee` plus role subtypes `manager`, `technician`, `atc`, then `airplane_model`, `airplane`, `expert`, `faa_test`, `test_event`.

```mermaid
erDiagram
    EMPLOYEE ||--o| MANAGER : "is a"
    EMPLOYEE ||--o| TECHNICIAN : "is a"
    EMPLOYEE ||--o| ATC : "is a"
    EMPLOYEE ||--o{ EXPERT : has
    AIRPLANE_MODEL ||--o{ EXPERT : "known by"
    AIRPLANE_MODEL ||--o{ AIRPLANE : "type of"
    FAA_TEST ||--o{ TEST_EVENT : "performed as"
    EMPLOYEE ||--o{ TEST_EVENT : records
    AIRPLANE ||--o{ TEST_EVENT : "tested in"
    EMPLOYEE { char9 ssn PK
      text name
      text password
      text address
      text phone
      numeric salary }
    AIRPLANE_MODEL { text model_number PK
      int capacity
      int weight }
    AIRPLANE { text reg_number PK
      text model_number FK }
    FAA_TEST { int test_number PK
      text name
      int max_score }
    TEST_EVENT { int test_number PK
      char9 ssn PK
      text reg_number PK
      date date PK
      interval duration
      int score }
```

Stored functions: `raise_salary`, `add_new_airplane`, `record_test_event` (score range and technician check).

### ATC schedule [Planned]
Drafted in project files `atc-scheduler/atc_schedule.sql`, not yet in the repo. Adds table `runway_slot` (airplane, Takeoff or Landing, runway, time, ATC employee, one movement per runway per time), view `airworthiness_status` (each airplane's latest test, `cleared` when score is at least 70% of max) and function `schedule_runway_slot` (ATC only, airplane must be cleared). Used by the Flask side service.

### Design changes proposed [Planned]
| Change | Reason |
|---|---|
| Add `employee.role` or a trigger enforcing a single role | Disjoint specialization is not enforced today |
| `expert.ssn` references `technician(ssn)` | Only technicians can have expertise |
| `ON DELETE RESTRICT` on `test_event` and `runway_slot` FKs, add `active` flag for soft delete | Preserve history |
| Add `employee.login_id` (unique), keep SSN as an attribute | SSN should not be the credential |
| `password` becomes `password_hash` (BCrypt), re-hashed at next login | Security (Epic 3) |
| `test_event.id` surrogate key plus unique index on the natural key | Simpler JPA entity and API, allows multiple tests per day |
| `max_score` and `score` CHECK `score <= max` via the function or trigger | Rule lives in the database too |
| Flyway migrations replace the drop-and-recreate script | Safe evolution (Epic 5) |

## 3.2 API contract [Planned]
Base path `/api`. JSON. Auth from Epic 3: `Authorization: Bearer <jwt>`. Roles: MANAGER, TECHNICIAN, ATC.

The URLs are first built as Flask JSON routes in Epic 2, then reimplemented with the same paths and JSON shapes in Spring Boot in Epic 3 (ADR-009).

| Method | Path | Role | Purpose | Epic |
|---|---|---|---|---|
| GET | /health | public | Liveness check | 3 |
| POST | /auth/login | public | Returns JWT | 3 |
| GET/POST | /employees | MANAGER | List, create | 2 |
| GET/PUT/DELETE | /employees/{ssn} | MANAGER | Read, update, delete | 2 |
| POST | /employees/raise | MANAGER | Body `{percent}` | 2 |
| PUT/DELETE | /employees/{ssn}/expertise/{model} | MANAGER | Add or remove expertise | 2 |
| CRUD | /models, /airplanes, /faa-tests | MANAGER | Fleet and test definitions | 2 |
| GET | /test-events | MANAGER | List, later filter by airplane, test, date | 2 |
| POST | /test-events | TECHNICIAN | Record a test through `record_test_event` | 3 |
| GET/POST/PUT | /atc/slots | ATC | Runway schedule. Spring Boot forwards to the Flask side service | 3 |
| GET | /atc/airworthy | ATC | Airplanes cleared to schedule | 3 |
| GET | /reports/pass-rates, /reports/technicians | MANAGER | Reports from the Flask side service | 4 |

Example: `POST /api/test-events`
```json
{ "testNumber": 1, "regNumber": "N12345", "date": "2026-11-29", "durationSeconds": 5400, "score": 92 }
```
201 returns the created event. 400 on validation, 401 missing or expired token, 403 wrong role, 404 unknown airplane or test, 409 duplicate. Errors use one JSON shape from a global error handler (RFC 7807 problem JSON).

## 3.3 Component design [Planned]
**Spring Boot API (`backend/`)**
```
com.airportdb
├── auth        JwtService, SecurityConfig, JwtFilter, LoginController
├── employee    EmployeeController, EmployeeService, EmployeeRepository, Role
├── fleet       ModelController, AirplaneController, services, repositories
├── testing     TestEventController, TestEventService, FaaTestController
├── pyservice   PyServiceClient (RestClient to Flask), AtcController, ReportController
└── common      ApiError, GlobalExceptionHandler, validation, config
```
Rules: controllers hold no business logic, services own transactions and rules, repositories are Spring Data interfaces, DTOs are separate from entities.

**Flask side service (`pyservice/`)**
Small app bound to localhost: runway scheduler (calls `schedule_runway_slot`, reads `airworthiness_status`) and report queries. No login of its own, since only Spring Boot reaches it.

**Frontend**
- Epics 1 and 2: `templates/base.html` layout, `static/style.css`, `static/app.js` (confirm, messages, search, sort), `static/api.js` (one `fetch()` wrapper with the base URL and error handling).
- Epic 4: `frontend/` from `yarn create vite --template react`, with MUI.
```
frontend/src
├── api/        client.js (fetch wrapper, adds JWT, handles 401)
├── layout/     AppBar + Drawer shell
├── pages/      Login, Employees, Models, Airplanes, FaaTests, Expertise, Tests, Technician, Atc, Reports
└── components/ shared table, form, confirm Dialog, Snackbar
```

## 3.4 Design principles and patterns
- High cohesion, low coupling: each module owns its tables, and talks to others through services.
- Repository pattern for data access, Strategy for password hashing (allow migration from SHA-256), DTO mapping at the boundary, a gateway client (`PyServiceClient`) for the side service.
- Today's Flask code repeats connect, query, close in every route. Planned fix for the Flask stages is a per-request connection helper and a small data-access module.

## 3.5 Security design
JWT with short expiry, BCrypt, role checks with `@PreAuthorize`, all secrets (DB password, JWT key) from environment variables, no SSN in logs. In development Vite proxies `/api` to Spring Boot, and in production one origin serves both, so no CORS rules are needed. The Flask side service listens on localhost only. nginx provides HTTPS.

## 3.6 UI design
Current: plain Jinja2 tables and forms, a list of links on `index.html`.
Epic 1: shared layout, top nav (Employees, Models, Airplanes, FAA Tests, Expertise, Tests, Logout) with the current page highlighted, consistent tables and buttons, a card dashboard and a small-screen media query.
Epic 2: live search, click-to-sort columns, and one page per area where clicking a row fills the form and Add, Save and Delete work without a reload.
Epic 4: React with MUI AppBar and Drawer. Screens: Login, Employees, Models, Airplanes, FAA Tests, Expertise, Test Results, Record Test (technician), Runway Schedule (ATC), Reports. MUI Table, a Dialog to confirm delete and a Snackbar for "Saved".
