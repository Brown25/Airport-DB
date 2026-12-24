# AirportDB roadmap: 5 epics, 3 stories each

We build towards this stack in layers, adding one new technology at a time on top of a working app:

**HTML + CSS → plain JavaScript + AJAX (Flask) → Java Spring Boot REST API → React + Material UI → EC2**

- **During [UI_PLAN.md](UI_PLAN.md):** Epics 1 and 2, on Flask.
- **After UI_PLAN.md:** Epics 3 to 5.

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
The JSON routes built in Flask in Epic 2 are the contract for everything after. Spring Boot in Epic 3 copies the same URLs and JSON shapes, so the JS pages switch backends without a rewrite. React in Epic 4 reuses the same API. PostgreSQL and the `airport` schema stay the whole way.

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

---

## Epic 2: JavaScript and AJAX (still Flask)
**Goal:** start small with delete confirmations, then search and sort, then AJAX. Flask gets JSON routes, and pages save with `fetch()` instead of reloading. Those JSON routes become the API contract for everything after.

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

### Story 2.2: Employees JSON API and a no-reload employees page
- **Card:** As a manager, I can add, edit and delete employees on one page without the page reloading, so that the app feels fast and I keep my place in the table.
- **Conversation:**
  - Define the contract: `GET /api/employees`, `POST /api/employees`, `PUT /api/employees/<ssn>` and `DELETE /api/employees/<ssn>`.
  - JSON fields: `ssn`, `name`, `address`, `phone`, `salary` and `role`. Never return the password.
  - Errors: 400 for invalid input, 404 for an unknown SSN and 409 for a duplicate SSN, each with `{"error": "..."}`. Today a duplicate SSN is ignored silently.
  - Add `static/api.js` with one `request(method, path, body)` function, a single `API_BASE` setting and error handling in one place. Changing `API_BASE` is how Epic 3 switches backends.
  - Clicking a table row fills the form. Add, Save and Delete then use `fetch()`.
  - Write the contract into `docs/API.md`.
- **Confirmation:**
  - `curl` checks of each route return the right status codes, including 409 for a duplicate SSN and 404 for an unknown one.
  - The employees page adds, edits and deletes with no full page reload. You can see this in the browser's Network tab, which shows only `fetch` requests.
  - A server error shows a visible message, not a silent failure.
  - The old `/employee/add` page still works until this one replaces it.
- **Estimate:** 8. **Priority:** Must.
- **INVEST:** The largest story. It is the template for 2.3, so it is kept whole to set the pattern once.

### Story 2.3: JSON API and fetch pages for every other resource
- **Card:** As a manager, I can manage models, airplanes, FAA tests and expertise, raise salaries and view airworthiness tests without page reloads, so that the whole app works the same way.
- **Conversation:**
  - Same pattern and error codes as 2.2, recorded in `docs/API.md`.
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
**Goal:** rebuild the same JSON routes in Spring Boot, one resource at a time, starting with employees. When a route is ready, point the JS pages at it. Flask keeps working the whole time and ends up as the ATC and reports service. JWT login comes in here.

### Story 3.1: Spring Boot project and the employees API
- **Card:** As a manager, I can use the employees page backed by Spring Boot with no visible change, so that the backend moves to Java without breaking anything.
- **Conversation:**
  - Create `backend/` from Spring Initializr: Java 21 and Spring Boot with Web, Data JPA, PostgreSQL, Validation and Actuator.
  - Connect to the existing `airport` database. Set `ddl-auto=validate` so Spring never changes the schema.
  - `GET /actuator/health` confirms it's up. This is the first piece of observability.
  - Add an `Employee` entity, a repository and a controller with the same URLs and JSON as `docs/API.md`.
  - Bean Validation (SSN must be 9 digits) and a `@RestControllerAdvice` that returns the same `{"error": ...}` shape and status codes.
  - Point only the employees page's `API_BASE` at Spring Boot. Every other page stays on Flask.
- **Confirmation:**
  - `/actuator/health` returns `UP`, including the database status.
  - The same `curl` checks from Story 2.2 pass against Spring Boot.
  - The employees page works with no visible change, and the other pages still use Flask.
  - Flask still runs and still serves everything else.
- **Estimate:** 8. **Priority:** Must.
- **INVEST:** Independent of the other resources. It sets the pattern for 3.2.

### Story 3.2: Move the other resources, and keep Flask for ATC and reports
- **Card:** As a manager, I can use every page on the Spring Boot API, so that there's one main backend, while the ATC scheduler and reports keep running on Flask.
- **Conversation:**
  - Port models, airplanes, FAA tests, expertise, salary raise and airworthiness tests, one resource per branch, like 2.3.
  - Call the stored procedures (`raise_salary`, `add_new_airplane`, `record_test_event`) from Spring rather than rewriting their rules in Java, so business rules stay in one place.
  - After each port, delete that resource's Flask JSON route.
  - What's left of Flask moves to `pyservice/` and keeps only the ATC runway scheduler and reports. It listens on localhost only.
  - Spring Boot calls it with a `RestClient` under `/api/atc/...` and `/api/reports/...`, so the browser only ever talks to Spring Boot.
- **Confirmation:**
  - All the Story 2.3 `curl` checks pass against Spring Boot.
  - Flask has no employee, model, airplane or FAA-test routes left.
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
  - `api.js` stores the token and sends `Authorization: Bearer ...`. A 401 sends you to the login page.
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
  - One Amazon Linux EC2 instance with Java 21 (Corretto), Python 3 and Postgres.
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

## Summary

| Epic | Stories | Points |
|---|---|---|
| 1. HTML and CSS | 1.1 layout and nav (3), 1.2 tables and forms (3), 1.3 dashboard and phone (2) | 8 |
| 2. JavaScript and AJAX | 2.1 confirm, search, sort (5), 2.2 employees API (8), 2.3 other resources (13) | 26 |
| 3. Spring Boot | 3.1 project and employees (8), 3.2 other resources and Flask side service (13), 3.3 JWT and roles (8) | 29 |
| 4. React and MUI | 4.1 app, layout and login (5), 4.2 manager pages (13), 4.3 technician, ATC and retire Swing (8) | 26 |
| 5. Ship it | 5.1 tests and migrations (8), 5.2 CI/CD (5), 5.3 EC2, HTTPS and monitoring (8) | 21 |

## Open questions
- Should the app go live on EC2 earlier, for example after Epic 2, so there's something to show sooner? That means redeploying after each epic.
- Should TypeScript come in with React in Epic 4, or stay on JavaScript?
