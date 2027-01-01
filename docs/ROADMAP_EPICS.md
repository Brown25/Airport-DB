# AirportDB roadmap: 10 epics

The goal is backend and full-stack work for defense and space roles, so Java comes first. Epics keep their numbers, because the tickets use them. **Sprints set the order.**

| Sprint | Work | Stories |
|---|---|---|
| Now | Finish form validation | 1.4 |
| 1 | Core business logic in Java, with JUnit, JaCoCo and GitHub Actions | 3.0, first part of 5.2 |
| 2 | API contract and Spring Boot endpoints, JWT, Postman | 3.1, 3.2, 3.3 |
| 3 | JavaScript and AJAX pages on the Spring Boot API | 2.1, 2.2, 2.3 |
| 4 | React and Material UI | 4.1, 4.2, 4.3 |
| 5 | Ship it: packaging, AWS, HTTPS | rest of 5.2, 5.3 |
| 6 | Fleet readiness and audit log | 6, 10.1 |
| 7 | Maintenance work orders | 7 |
| 8 | Mission planner | 8 |
| 9 | Go/no-go approval and access control | 9, 10.2 to 10.4 |

Plan pages: [Sprint 1](mockups/sprint1-plan.html) and [Sprint 2](mockups/sprint2-api-plan.html).

Design background (requirements, architecture and ADRs, design, testing, operations, maintenance backlog) is in [swebok/README.md](swebok/README.md). This file is the backlog.

## Story format
The format comes from the course note `[[03-requirements-engineering]]`:
- **Card:** As a <role>, I can <goal> so that <value>.
- **Conversation:** details, decisions and open questions.
- **Confirmation:** the acceptance tests that decide when the story is done.
- **Estimate:** story points on the 1, 2, 3, 5, 8, 13 scale, where 1 point is about one focused evening.
- **Priority:** MoSCoW. Must, Should, Could or Won't (this time).
- **INVEST:** Independent, Negotiable, Valuable, Estimable, Small, Testable. Anything that fails "Small" is split.

## How each iteration runs
1. One small feature per branch, for example `epic2/employees-json-api`.
2. Claude writes the plan and you approve it.
3. Claude builds it, or you build it and Claude reviews.
4. You test it locally against the Confirmation list.
5. Merge to `main`.

Nothing moves to the next layer until the current one works.

## The API contract
The contract (`docs/API.md`) is written at the start of Sprint 2, before any endpoint. Spring Boot implements it, the JavaScript pages in Epic 2 use it, and React in Epic 4 reuses it. PostgreSQL and the `airport` schema stay the whole way. See [ADR-0009](adr/0009-stable-json-url-contract.md).

---

## Epic 1: HTML and CSS (Flask, no JavaScript)
**Goal:** the existing Flask pages get a shared layout, a nav bar, and styled tables and forms. Nothing changes in how they work, so it's easy to check.
**Done so far:** `static/style.css` is linked from every template (commit `2a3fcaa`).

> **Settled 2026-12-09.** Rory writes the code, and Claude reviews. Step-by-step guidance is in [guides/EPIC1_HOWTO.md](guides/EPIC1_HOWTO.md). Branches follow GitFlow: `main` → `develop` → `feature/<story>`.

### Story 1.1: Shared layout and nav bar (layout A: nav + tabs)
- **Card:** As a manager, I can move between any two areas of the app from a nav bar on every page, so that I don't have to go back to the dashboard each time.
- **Conversation:**
  - **Design rule** (tabs vs dropdowns): tabs are for views the user repeatedly looks at, and dropdowns are for a one-off conscious choice. So Areas go in the nav bar, Add, Update and Delete go in a tab row, and the form selects (Role, Model) stay dropdowns. Mockup: [mockups/nav-options.html](mockups/nav-options.html).
  - Add `templates/base.html` with a title block, a content block, the CSS link and the nav. Every page extends it.
  - Nav: Home, Employees, Models, Airplanes, FAA Tests, Expertise, Salaries, Tests and Logout. Each Area link goes to its Add page.
  - The nav shows only when someone is logged in (`session.get('username')`), so `login.html` extends the same base with no special block.
  - Highlight the current Area with `request.endpoint` in Jinja, by prefix: `employee_*`, `model_*`, `airplane_*`, `faa_test_*`, `expertise`, `update_salaries` and `tests`. No Python change is needed.
  - Add a shared tab row (Add | Update | Delete) as one Jinja include, shown in the four Areas that have three pages. The active tab follows the endpoint. Delete is styled as a danger tab.
  - The Back links stay for now.
- **Confirmation:**
  - Every page except login shows the same nav, and the current Area is highlighted.
  - The login page shows no nav.
  - Employees, Models, Airplanes and FAA Tests show the tab row, with the active tab highlighted. The other pages don't.
  - No template has its own `<head>` except `base.html`.
  - Every existing form still submits and behaves as before. Back links still work.
- **Estimate:** 3. **Priority:** Must.
- **INVEST:** Independent. It touches only templates (no Flask change). Small and Testable by clicking through each page.

### Story 1.2: Consistent tables, forms and buttons
- **Card:** As a manager, I can read tables and fill in forms that all look and behave the same way, so that I make fewer mistakes when entering data.
- **Conversation:**
  - Give every input a `<label>`, not just a placeholder. That's better for accessibility and stays visible while typing.
  - Required fields: a visible `*`, plus `required` except for Name and Password on the employee form, which the server checks. There, **Name and Password are required on Add only**. In Update they stay optional (a blank password keeps the old one), and Delete shows just the SSN.
  - Button styles: primary (Add, Save) and danger (Delete). One shared rule covers every Delete form.
  - Remove the `<br>` tags from the forms and use CSS spacing instead.
  - **Fix M-3 (confirmed in the code):** `airplane_delete` never passes `models`, but `airplanes.html` always renders a `required` model dropdown, so the Delete form can't be submitted. Show the dropdown only when `action != 'Delete'`, as `employees.html` already does. This is a template-only fix.
- **Confirmation:**
  - Every form field has a visible label.
  - Add Employee blocks an empty Name or Password. Update Employee accepts them empty.
  - Delete buttons are red, and Add and Save buttons are blue.
  - The airplane Delete form submits and deletes the airplane.
  - The browser blocks submitting a form with a `required` field left empty.
- **Estimate:** 3. **Priority:** Must.
- **INVEST:** Independent of 1.1 and can be built in either order, but it is easier after 1.1, because the shared layout means the form markup changes happen in fewer places. Testable per form.

### Story 1.3: Dashboard cards and phone layout
- **Card:** As a manager, I can see the app's areas as cards and use the app on my phone, so that I can check things away from my desk.
- **Conversation:**
  - The nav already links to every Area, so the dashboard cards are a second way in and a landing page after login.
  - Replace the link lists on `index.html` with one card per Area (short description plus its links), using CSS grid.
  - Add a media query for screens under 700px: the nav wraps and tables scroll sideways inside their container.
  - Test with the browser's device toolbar at 375px wide. The mockup's phone-width button is a quick reference.
  - No live counts. They need a Flask change, which belongs to Epic 2.
- **Confirmation:**
  - The dashboard shows one card per Area, with its links.
  - At 375px wide there is no horizontal page scroll, only inside the tables.
  - Every page is usable at 375px: you can reach the nav, submit forms and read tables.
- **Estimate:** 2. **Priority:** Should.
- **INVEST:** Valuable on its own. Small.

### Story 1.4: Input validation for every form
- **Card:** As a manager, I get a clear message when I enter bad data, so that nothing crashes, fails silently or saves a blank record.
- **Conversation:**
  - Employees already have this (Story 1.2). Airplanes, models, FAA tests, salaries and expertise don't.
  - The rules are in the tickets, [#24](https://github.com/Brown25/Airport-DB/issues/24) to [#31](https://github.com/Brown25/Airport-DB/issues/31).
  - Sprint 1 rewrites the same rules in Java.
- **Confirmation:**
  - No form returns a server error on bad input.
  - Every rejected input shows a message and keeps what was typed.
  - A delete that would remove related records is blocked, with the reason.
- **Estimate:** not set. **Priority:** Must.

---

## Epic 2: JavaScript and AJAX
**Goal:** start small with delete confirmations, then search and sort, then AJAX: pages that save with `fetch()` instead of reloading, calling the Spring Boot API.

> **Sprint 3.** The API already exists from Sprint 2, so Stories 2.2 and 2.3 are the pages only. Their estimates were made for the routes and the pages together.

### Story 2.1: First JavaScript (confirm, search, sort)
- **Card:** As a manager, I can confirm before deleting, search a table and sort by any column, so that I find records quickly and don't delete by accident.
- **Conversation:**
  - One file, `static/app.js`, loaded from `base.html`, with no libraries.
  - A `confirm()` dialog on every Delete form submit.
  - A search box above each table that hides rows not containing the text, case-insensitive.
  - Clicking a column header sorts that column, and clicking again reverses it. Numbers sort as numbers, not text.
  - A success message after a save that fades out after 3 seconds. Flask needs `flash()` for this, so that's a small backend change.
- **Confirmation:**
  - Cancelling the confirm leaves the record in the database.
  - Typing in search filters rows as you type, and clearing it shows all rows.
  - Salary sorts numerically, so 9000 comes before 60000.
  - After Add, a "Saved" message appears and then fades.
  - With JavaScript turned off, every page still works without these extras.
- **Estimate:** 5. **Priority:** Must.
- **INVEST:** Could split into confirm+flash and search+sort if it runs long. Testable in the browser.

### Story 2.2: A no-reload employees page
- **Card:** As a manager, I can add, edit and delete employees on one page without the page reloading, so that the app feels fast and I keep my place in the table.
- **Conversation:**
  - Use the Sprint 2 contract: `GET /api/employees`, `POST /api/employees`, `PUT /api/employees/<ssn>` and `DELETE /api/employees/<ssn>`.
  - JSON fields: `ssn`, `name`, `address`, `phone`, `salary` and `role`. Never return the password.
  - Errors: 400 for invalid input, 404 for an unknown SSN and 409 for a duplicate SSN, each with `{"error": "..."}`. Today a duplicate SSN is ignored silently.
  - Add `static/api.js` with one `request(method, path, body)` function, a single `API_BASE` setting and error handling in one place. `API_BASE` points at Spring Boot, which must allow requests from the Flask pages (CORS).
  - Clicking a table row fills the form. Add, Save and Delete then use `fetch()`.
- **Confirmation:**
  - `curl` checks of each route return the right status codes, including 409 for a duplicate SSN and 404 for an unknown one.
  - The employees page adds, edits and deletes with no full page reload. You can see this in the browser's Network tab, which shows only `fetch` requests.
  - A server error shows a visible message, not a silent failure.
  - The old `/employee/add` page still works until this one replaces it.
- **Estimate:** 8. **Priority:** Must.
- **INVEST:** The largest story. It is the template for 2.3, so it is kept whole to set the pattern once.

### Story 2.3: Fetch pages for every other resource
- **Card:** As a manager, I can manage models, airplanes, FAA tests and expertise, raise salaries and view airworthiness tests without page reloads, so that the whole app works the same way.
- **Conversation:**
  - Same pattern as 2.2, using the routes in `docs/API.md`.
  - Routes: `/api/models`, `/api/airplanes`, `/api/faa-tests`, `/api/expertise`, `POST /api/salaries/raise` and `GET /api/airworthiness-tests` (read only).
  - Date and duration values are sent as ISO strings.
  - Remove each old HTML route once its fetch page works.
  - It is too big for one branch, so do one resource per branch: 2.3a models, 2.3b airplanes, 2.3c FAA tests, 2.3d expertise and salary, 2.3e airworthiness tests.
- **Confirmation:**
  - Each resource has GET, POST, PUT and DELETE where it makes sense, with matching `curl` checks.
  - Deleting a model that airplanes use returns 409 with a clear message, not a 500.
  - No page in the app does a full reload on save.
  - `docs/API.md` lists every route with an example request and response.
- **Estimate:** 13 (an epic-sized story, split into 5 parts of 2 or 3 points). **Priority:** Must.
- **INVEST:** Fails Small as a whole, so it's split per resource, and each part is Independent.

---

## Epic 3: Java Spring Boot REST API
**Goal:** write the rules in Java, then expose them as a JSON API with login and roles. Flask keeps running the whole time and ends up as the ATC and reports service.

### Story 3.0: Core business rules in Java (Sprint 1)
- **Card:** As a developer, I have the app's rules in tested Java classes, so that the API can rely on them.
- **Conversation:**
  - Create `backend/` with Spring Initializr: Java 17 and Maven.
  - Service classes hold the rules, and repository interfaces are faked in tests. Nothing depends on HTTP or a running database.
  - JUnit for unit tests, and JaCoCo for coverage.
  - GitHub Actions builds and tests every pull request (the first part of Story 5.2).
- **Confirmation:**
  - Each rule has tests for a valid value, an invalid value and the boundaries.
  - `./mvnw verify` passes locally and in GitHub Actions, and writes a coverage report.
- **Estimate:** not set. **Priority:** Must.

### Story 3.1: The API contract and the employees API
- **Card:** As a manager, I can use the employees page backed by Spring Boot with no visible change, so that the backend moves to Java without breaking anything.
- **Conversation:**
  - Write the contract for every route in `docs/API.md` first.
  - Add Web, Data JPA, PostgreSQL, Validation and Actuator to the `backend/` project from Story 3.0.
  - Connect to the existing `airport` database. Set `ddl-auto=validate` so Spring never changes the schema.
  - `GET /actuator/health` confirms it's up. This is the first piece of observability.
  - Add an `Employee` entity, a repository and a controller with the same URLs and JSON as `docs/API.md`.
  - Bean Validation (SSN must be 9 digits) and a `@RestControllerAdvice` that returns the same `{"error": ...}` shape and status codes.
  - Postman collection for every route, kept in `backend/postman/`. No page uses the API until Epic 2.
- **Confirmation:**
  - `/actuator/health` returns `UP`, including the database status.
  - `curl` and Postman checks return the status codes in the contract.
  - Flask still runs and still serves everything else.
- **Estimate:** 8. **Priority:** Must.
- **INVEST:** Independent of the other resources. It sets the pattern for 3.2.

### Story 3.2: Move the other resources, and keep Flask for ATC and reports
- **Card:** As a manager, I can use every page on the Spring Boot API, so that there's one main backend, while the ATC scheduler and reports keep running on Flask.
- **Conversation:**
  - Port models, airplanes, FAA tests, expertise, salary raise and airworthiness tests, one resource per branch, like 2.3.
  - Call the stored procedures (`raise_salary`, `add_new_airplane`, `record_test_event`) from Spring rather than rewriting their rules in Java, so business rules stay in one place.
  - What's left of Flask moves to `pyservice/` and keeps only the ATC runway scheduler and reports. It listens on localhost only.
  - Spring Boot calls it with a `RestClient` under `/api/atc/...` and `/api/reports/...`, so the browser only ever talks to Spring Boot.
- **Confirmation:**
  - Every route in `docs/API.md` passes its Postman checks.
  - The ATC schedule works through Spring Boot at `/api/atc/...`, which proxies to Flask.
  - Stopping Flask breaks only the ATC and reports pages, with a clear 503 message. Everything else keeps working.
- **Estimate:** 13 (split per resource). **Priority:** Must.
- **INVEST:** Split per resource for Small. The Flask side-service part can be its own branch.

### Story 3.3: JWT login and roles
- **Card:** As a manager, technician or ATC, I can log in once and only see and do what my role allows, so that the data is protected.
- **Conversation:**
  - Add Spring Security. `POST /api/auth/login` takes an SSN and password and returns a signed JWT that holds the SSN and role and expires after 1 hour.
  - A filter checks the token on every `/api/**` call. Roles map from the `manager`, `technician` and `atc` tables.
  - Move passwords from unsalted SHA-256 to BCrypt. When a user logs in with the old hash, check it and then re-hash with BCrypt, so nobody has to reset.
  - The JWT signing key comes from an environment variable and is never committed.
  - In Sprint 3, `api.js` stores the token and sends `Authorization: Bearer ...`. A 401 sends you to the login page.
- **Confirmation:**
  - Calling `/api/employees` without a token returns 401.
  - A technician token gets 403 on `/api/employees` but can record a test.
  - After a user logs in once, their `password` column holds a BCrypt hash, starting with `$2`.
  - An expired or tampered token returns 401.
- **Estimate:** 8. **Priority:** Must.
- **INVEST:** Independent of 3.2 once 3.1 exists. Testable with `curl` and different tokens.

---

## Epic 4: React and Material UI
**Goal:** rebuild one page at a time with React and Material UI on the same API. The JS pages keep running until each React page replaces its counterpart.

### Story 4.1: React app, layout and login
- **Card:** As any user, I can log in to a modern React app and reach my pages from a side menu, so that the app is easier to use.
- **Conversation:**
  - Run `yarn create vite frontend --template react`, then add MUI and React Router.
  - In development, Vite proxies `/api` to Spring Boot, so there is no CORS setup.
  - An MUI AppBar and Drawer. The menu items shown depend on the role in the JWT.
  - The login page stores the token. A protected-route wrapper sends you back to login on a 401 or an expired token.
- **Confirmation:**
  - `yarn dev` serves the app, and login works with a seeded manager.
  - A technician sees only technician items in the menu.
  - Deleting the token, or letting it expire, sends you to login.
  - The old JS pages still work alongside.
- **Estimate:** 5. **Priority:** Must.
- **INVEST:** Independent of the individual pages. It's the shell they plug into.

### Story 4.2: Manager pages in React, one at a time
- **Card:** As a manager, I can manage employees, models, airplanes, FAA tests and expertise in React pages, so that I get a faster, consistent interface.
- **Conversation:**
  - One page per branch, starting with employees.
  - Each page has an MUI Table, a form filled by clicking a row, a Dialog to confirm delete and a Snackbar for "Saved" and for errors.
  - Reuse one `api.js`-style helper, ported from Epic 2.
  - When a React page is done, remove its plain-JS counterpart.
- **Confirmation:**
  - Each React page passes the same Confirmation list as its Epic 2 page.
  - API errors show in a Snackbar, and nothing fails silently.
  - Each old JS page is deleted only after its React page passes.
- **Estimate:** 13 (split per page, 2 or 3 points each). **Priority:** Must.
- **INVEST:** Split per page for Small. Each part is Independent.

### Story 4.3: Technician, ATC and reports pages, and retire Swing
- **Card:** As a technician, I can record an airworthiness test in the browser, and as ATC I can schedule runway slots, so that nobody needs the desktop Swing app.
- **Conversation:**
  - The technician page records tests through `record_test_event`, which enforces the score rule the Swing app skipped.
  - The ATC page shows the runway schedule, and lets you schedule only airworthy planes (latest test at least 70% of max score).
  - The reports page shows pass rates per model and technician activity, from the Flask side service.
  - After the technician page works, delete `AirplaneTestApp.java` and the JDBC jar, and update the README.
- **Confirmation:**
  - A technician records a test, and it appears for the manager.
  - A score over the max is rejected with the procedure's message.
  - ATC can't schedule a plane that failed its latest test.
  - `AirplaneTestApp.java` and `postgresql-42.7.5.jar` are gone from the repo.
- **Estimate:** 8. **Priority:** Should.
- **INVEST:** Could split technician and ATC/reports into separate branches.

---

## Epic 5: Ship it (tests, CI/CD and EC2)
**Goal:** add tests, then deploy to EC2 with HTTPS. This epic is where integration testing, CI/CD and observability come together.

### Story 5.1: Automated tests and versioned migrations
> **Replaced for now.** JUnit, JaCoCo and Postman arrive in Sprints 1 and 2. The other test tools and Flyway below are not planned.

- **Card:** As a developer, I can run one command that tests the whole app against a real database, so that I can change code without fear.
- **Conversation:**
  - Move `create_database.sql` (and `atc_schedule.sql`) into Flyway migrations (`V1__schema.sql`, `V2__atc.sql`), so the schema is versioned.
  - **Unit tests:**
    - JUnit for services and validation.
    - pytest for the Flask scheduler rules.
    - Vitest and React Testing Library for key pages.
  - **Integration tests:**
    - Spring Boot with MockMvc and Testcontainers. A real Postgres starts in Docker, Flyway loads the schema, and the tests call the API.
    - Cover the stored procedures and the 400, 404 and 409 error paths.
  - Count only tests that exist, and report the real number.
- **Confirmation:**
  - `./mvnw verify` starts Postgres, migrates and passes the integration tests.
  - `pytest` and `yarn test` pass.
  - Breaking a stored procedure's rule makes an integration test fail.
  - A fresh database built by Flyway matches the current schema.
- **Estimate:** 8. **Priority:** Must.
- **INVEST:** Independent of deployment. Testable by deliberately breaking code.

### Story 5.2: CI/CD pipeline
> Building and testing every pull request starts in Sprint 1. Packaging and deployment stay in Sprint 5.

- **Card:** As a developer, I can see every pull request built and tested automatically, and `main` packaged ready to deploy, so that broken code never reaches production.
- **Conversation:**
  - GitHub Actions on every pull request: build, run the unit and integration tests (Testcontainers works on GitHub's runners), run the frontend tests and lint.
  - Maven copies the React build into Spring Boot's static folder, so one `airport.jar` serves both.
  - On merge to `main`, build `airport.jar` and save it as a release artifact.
  - Branch protection on `main`: CI must pass before merging.
  - Later: an automatic deploy step to EC2 over SSH or AWS CodeDeploy, using GitHub secrets.
- **Confirmation:**
  - A pull request with a failing test shows a red check and can't be merged.
  - A merge to `main` produces a downloadable `airport.jar`.
  - `java -jar airport.jar` serves the React app and the API on one port.
- **Estimate:** 5. **Priority:** Must.
- **INVEST:** Depends on 5.1 for tests to run. Small and Testable with a deliberately failing pull request.

### Story 5.3: Deploy to EC2 with HTTPS, monitoring and backups
- **Card:** As a recruiter or user, I can open the app at a real HTTPS address, so that the project is live and demonstrable.
- **Conversation:**
  - One Amazon Linux EC2 instance with Java 17 (Corretto), Python 3 and Postgres.
  - Spring Boot and Flask (under gunicorn) each run as a systemd service.
  - nginx in front with a Let's Encrypt certificate. Only ports 80 and 443 are open, and Flask stays on localhost.
  - Secrets (DB password, JWT key) come from environment variables, never the repo.
  - **Observability:**
    - Structured logs to `journalctl`.
    - `/actuator/health` checked by an uptime monitor.
    - Actuator metrics (request count, latency).
    - A request ID on every log line.
  - A nightly `pg_dump` backup via cron, with one test restore.
- **Confirmation:**
  - `https://<your-domain>` loads, with a valid certificate.
  - A reboot brings both services back automatically.
  - Port 5432 and the Flask port are unreachable from the internet.
  - The health check alerts when Spring Boot is stopped.
  - A backup from the previous night restores into a fresh database.
- **Estimate:** 8. **Priority:** Must.
- **INVEST:** Could split HTTPS/nginx and backups/monitoring into separate branches.

---

## Epics 6 to 10: mission planning and fleet readiness
**Goal:** turn AirportDB from a records app into a system that answers "Can this mission go, and who approved it?" These come after Epics 1 to 5 and use Spring Boot and React. Mockups: [mockups/epics-overview.html](mockups/epics-overview.html).

- **Build order:** 6, then 10.1 (audit log), then 7, 8, 9 and the rest of 10. That way the later epics record their changes from the start.
- **If time is short:** build simple versions of 6, 8 and 9. They carry most of the demo.
- **Out of scope:** live telemetry, C++ and satellite signals. Those belong to the separate OrbitalWatch project.
- **Demo:** a plane fails a test, it is grounded, its mission loses approval, the planner swaps in another plane, and the mission is re-approved.

---

## Epic 6: Fleet readiness
**Goal:** one board that shows whether each plane can fly, and why.

### Story 6.1: Readiness rule
- **Card:** As a manager, I can see each plane's status, so that I never plan around a grounded one.
- **Conversation:**
  - Statuses: Ready, At risk and Grounded. Each comes with a reason.
  - A plane passes at 70% or more of the test's max score. Start from the `airworthiness_status` view on `atc-feature`.
  - Open question: does the latest test decide, or must a plane pass every type of FAA test?
- **Confirmation:**
  - 70 out of 100 is Ready, and 69 is Grounded.
  - A plane with no test on record is Grounded.
- **Estimate:** 3. **Priority:** Must.
- **INVEST:** Small. Testable at the boundary scores.

### Story 6.2: Readiness board
- **Card:** As a manager, I can filter planes by status and model, so that I find problems fast.
- **Conversation:**
  - A React page on `GET /api/readiness`, with filters for status and model.
  - Show the status as text, not only as a color.
- **Confirmation:**
  - Every plane shows a status and a reason.
  - The filters work together, and clearing them shows every plane.
- **Estimate:** 3. **Priority:** Must.
- **INVEST:** Depends on 6.1.

### Story 6.3: Tests due soon
- **Card:** As a manager, I can see which tests are due soon, so that planes aren't grounded by surprise.
- **Conversation:**
  - `faa_test` needs a new column for how often the test repeats, added as a Flyway migration.
  - Due within 7 days means At risk. Overdue means Grounded.
- **Confirmation:**
  - A test due in 7 days shows At risk, and one due in 8 days doesn't.
  - An overdue plane is Grounded.
- **Estimate:** 3. **Priority:** Should.
- **INVEST:** Depends on 6.1. Small.

---

## Epic 7: Maintenance work orders
**Goal:** a failed test becomes a tracked repair that a second person inspects.

### Story 7.1: Open a work order when a plane fails
- **Card:** As a manager, I get a work order when a plane fails a test, so that no failure is missed.
- **Conversation:**
  - Save the test result and the work order in one transaction, so there is never one without the other.
- **Confirmation:**
  - A failed test creates exactly one work order. A passed test creates none.
  - If creating the work order fails, the test result isn't saved either.
- **Estimate:** 5. **Priority:** Should.
- **INVEST:** Valuable on its own, even before the later steps exist.

### Story 7.2: Assign a qualified technician
- **Card:** As a manager, I can only assign technicians who are experts on that model, so that repairs are done by qualified people.
- **Conversation:**
  - Use the existing `expert` table. The server checks it, not only the dropdown.
- **Confirmation:**
  - Assigning a technician without that expertise is rejected with a clear message.
- **Estimate:** 3. **Priority:** Should.
- **INVEST:** Depends on 7.1. Small.

### Story 7.3: Repair, inspect and close
- **Card:** As an inspector, I can approve someone else's repair, so that mistakes are caught.
- **Conversation:**
  - Steps: Open, Assigned, Repaired, Awaiting inspection, Closed.
  - Closing the work order doesn't make the plane Ready. It still has to pass a new test.
- **Confirmation:**
  - Steps can't be skipped, such as Open straight to Closed.
  - Inspecting your own repair is rejected.
  - The plane stays Grounded until it passes a new test.
- **Estimate:** 5. **Priority:** Should.
- **INVEST:** Depends on 7.2. Testable for each allowed and blocked step.

---

## Epic 8: Mission planner (flagship)
**Goal:** schedule planes, crews and runways. The server checks every change and explains what's wrong.

### Story 8.1: Create a mission
- **Card:** As a planner, I can create a mission with a plane, crew, route and times, so that everyone works from one plan.
- **Conversation:**
  - New tables for missions, airports, crew and crew qualifications.
  - Add a Planner role. Store times in UTC.
- **Confirmation:**
  - A mission saves and reloads with the same details.
  - An end time before the start time is rejected.
- **Estimate:** 5. **Priority:** Must.
- **INVEST:** Sets up the data for the rest of the epic.

### Story 8.2: Conflict checks
- **Card:** As a planner, I can see every problem with a mission at once, so that I can fix them together.
- **Conversation:**
  - Check for overlapping planes, crews and runways, unqualified crew and grounded planes.
  - `runway_slot` on `atc-feature` only blocks the exact same time. This needs time ranges that overlap.
  - Enforce overlaps in PostgreSQL too, so two requests at the same moment can't both succeed.
- **Confirmation:**
  - Overlapping bookings are rejected, and back-to-back ones are allowed.
  - A mission with three problems returns all three.
  - Two overlapping requests sent together leave only one mission saved.
- **Estimate:** 8. **Priority:** Must.
- **INVEST:** Could split by type of check. Highly Testable.

### Story 8.3: Timeline
- **Card:** As a planner, I can drag a mission to a new time, so that I can see whether it still works.
- **Conversation:**
  - One row each for planes, crews and runways.
  - Also allow typing the new time, for keyboard users.
- **Confirmation:**
  - A move with a conflict goes back to its old time and shows the reason.
- **Estimate:** 8. **Priority:** Should.
- **INVEST:** Could split into a read-only timeline, then dragging.

### Story 8.4: Safe editing
- **Card:** As a planner, I'm warned if someone changed a mission while I was editing it, so that I don't overwrite their work.
- **Conversation:**
  - Optimistic locking: a version number on each mission, using `@Version` in JPA.
- **Confirmation:**
  - When two people save the same version, the second gets a 409 and a clear message.
- **Estimate:** 3. **Priority:** Must.
- **INVEST:** Small. Testable with two requests.

### Story 8.5: Map of the schedule
- **Card:** As a planner, I can move a slider through the day, so that I can see where each plane should be.
- **Conversation:**
  - Work out the position from the planned route and the time. No live tracking.
  - Label it as planned positions.
- **Confirmation:**
  - A plane is at its start before takeoff, halfway at the middle time, and at its destination after landing.
- **Estimate:** 5. **Priority:** Could.
- **INVEST:** Independent of 8.3 and 8.4.

---

## Epic 9: Go/no-go approval
**Goal:** a mission launches only when three roles agree, based on the plane's current status.

### Story 9.1: Sign off by role
- **Card:** As an approver, I can mark go or no-go for my own role, so that responsibility is clear.
- **Conversation:**
  - Roles: Maintenance, Operations and Mission commander. A no-go needs a comment.
- **Confirmation:**
  - Two approvals out of three is still no-go.
  - One person can't sign for two roles.
- **Estimate:** 5. **Priority:** Must.
- **INVEST:** Depends on 3.3 for roles and 8.1 for missions.

### Story 9.2: Cancel approval automatically
- **Card:** As a mission commander, I know an approval always reflects the plane's current status, so that I never launch on old information.
- **Conversation:**
  - Grounding a plane, or changing the mission's plane, crew or time, cancels its approvals.
- **Confirmation:**
  - Grounding a plane cancels approval on all of its future missions, and not on past ones.
  - All three roles must sign again.
- **Estimate:** 5. **Priority:** Must.
- **INVEST:** Depends on 6.1 and 9.1.

### Story 9.3: Launch check
- **Card:** As operations, I can only launch a fully approved mission, so that the process can't be skipped.
- **Conversation:**
  - Check approvals and readiness again at launch, on the server.
- **Confirmation:**
  - Launching without all three approvals returns 409 with the reason.
- **Estimate:** 2. **Priority:** Must.
- **INVEST:** Depends on 9.1. Small.

---

## Epic 10: Audit and access control
**Goal:** every change leaves a record, and each role can do only what it should.

### Story 10.1: Audit log
- **Card:** As a manager, I can see who changed a record, when, and what it was before, so that every change can be traced.
- **Conversation:**
  - Build this straight after Epic 6.
  - Save the audit row in the same transaction as the change. Never log passwords.
- **Confirmation:**
  - Every create, update and delete adds one audit row with the old and new values.
  - The app's database user can't update or delete audit rows.
- **Estimate:** 5. **Priority:** Must.
- **INVEST:** Independent of Epics 7 to 9.

### Story 10.2: Permissions for the new roles
- **Card:** As an admin, I can trust the server to limit each role, so that hiding a button isn't the only protection.
- **Conversation:**
  - Extends Story 3.3 to the planner, inspector and approver roles.
  - Write a table of roles and routes, and test every combination.
- **Confirmation:**
  - The wrong role gets 403 on every protected route.
- **Estimate:** 3. **Priority:** Must.
- **INVEST:** Testable from the table.

### Story 10.3: Employee ID instead of SSN
- **Card:** As an employee, I log in with an employee ID, so that my Social Security number isn't used or shown.
- **Conversation:**
  - SSN is the primary key of `employee` and is used by five other tables, so this is a careful migration.
  - Open question: do this earlier, before Epic 2 puts `ssn` in the API contract? Changing it later means changing the API and every page.
- **Confirmation:**
  - No page, URL or API response contains an SSN.
  - Existing employees keep their roles, expertise and test history.
- **Estimate:** 8. **Priority:** Should.
- **INVEST:** Could split into the database, then the API and pages.

### Story 10.4: Security checks in CI
- **Card:** As a developer, I can see vulnerable libraries on every pull request, so that I fix them before merging.
- **Conversation:**
  - Add dependency scanning to the GitHub Actions pipeline from Story 5.2.
- **Confirmation:**
  - A pull request that adds a library with a known serious vulnerability fails the check.
- **Estimate:** 2. **Priority:** Should.
- **INVEST:** Depends on 5.2. Small.

---

## Summary

| Epic | Stories | Points |
|---|---|---|
| 1. HTML and CSS | 1.1 layout and nav (3), 1.2 tables and forms (3), 1.3 dashboard and phone (2), 1.4 validation (not set) | 8 |
| 2. JavaScript and AJAX | 2.1 confirm, search, sort (5), 2.2 employees page (8), 2.3 other resources (13) | 26 |
| 3. Spring Boot | 3.0 business rules (not set), 3.1 project and employees (8), 3.2 other resources and Flask side service (13), 3.3 JWT and roles (8) | 29 |
| 4. React and MUI | 4.1 app, layout and login (5), 4.2 manager pages (13), 4.3 technician, ATC and retire Swing (8) | 26 |
| 5. Ship it | 5.1 tests and migrations (8), 5.2 CI/CD (5), 5.3 EC2, HTTPS and monitoring (8) | 21 |
| 6. Fleet readiness | 6.1 readiness rule (3), 6.2 board (3), 6.3 tests due soon (3) | 9 |
| 7. Maintenance work orders | 7.1 open on failure (5), 7.2 assign (3), 7.3 repair, inspect and close (5) | 13 |
| 8. Mission planner | 8.1 create a mission (5), 8.2 conflict checks (8), 8.3 timeline (8), 8.4 safe editing (3), 8.5 map (5) | 29 |
| 9. Go/no-go approval | 9.1 sign off (5), 9.2 cancel automatically (5), 9.3 launch check (2) | 12 |
| 10. Audit and access control | 10.1 audit log (5), 10.2 permissions (3), 10.3 employee ID (8), 10.4 security checks (2) | 18 |
| **Total** | Not counting 1.4 and 3.0 | **191** |

## Open questions
- Should the app go live on EC2 earlier, for example after Sprint 2, so there's something to show sooner? That means redeploying after each epic.
- Should TypeScript come in with React in Epic 4, or stay on JavaScript?
