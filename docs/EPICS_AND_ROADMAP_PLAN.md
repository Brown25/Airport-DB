# Plan: UI epic, guided learning notes, and production roadmap

## Context
Rory is building AirportDB (Flask + PostgreSQL + Java Swing) to land a backend SWE role, and wants to learn by applying, not just reading. Three deliverables:
1. Turn the finished CSS work (commit `2a3fcaa`, PR #1, plus the input-box fixes `4d045cc` and `ab240cd`) and `docs/UI_PLAN.md` into an interview-style explanation, and an epic with user stories.
2. Start a guided-learning system in the OpenKnowledge vault: learn, practice, **apply (most important)**, teach, and write a recap, for each concept, from a software design and trade-off point of view. Start with caching, load balancing and replication.
3. Write a production roadmap (CI/CD, integration tests, observability, plus other production-level work) as an epic with stories that **Rory builds**, with Claude reviewing and pairing. Claude does not implement it in this task.

Story format comes from the course note `swe-concepts/03-requirements-engineering.md`: **Card** ("As a <role>, I can <goal> so that <value>"), **Conversation** (details and open questions), **Confirmation** (acceptance tests), **Estimate** (story points: 1, 2, 3, 5, 8, 13), **Priority** (MoSCoW), and an **INVEST** check. Epics are stories too large to estimate, split into smaller ones. Definitions are cited, not invented.

## Where things go
- **Repo** (`/Users/rorybrown-bptech/GIT/Airport-DB`): create branch `docs/epics-and-roadmap` from `main` first. Don't commit until asked.
- **Vault** (`/Users/rorybrown-bptech/Documents/OpenKnowledge/Swe goals/guided_learning/`, currently empty): write with the OpenKnowledge MCP tools (`mcp__open-knowledge__write`), loaded via ToolSearch. If they can't target this vault, fall back to plain Markdown files. Use `[[wiki links]]` to vault notes such as `[[03-requirements-engineering]]`, `[[09-coupling-cohesion]]` and `[[08-single-responsibility-principle]]`. Frontmatter follows the vault's `notes/.ok/templates/note.md` (`type`, `description`, `created`, `author: Rory Brown`, `tags`).

## Part 1: UI work in the repo
New file `docs/UI_EPIC.md`, linked from `docs/UI_PLAN.md`:
- **Interview-style walkthrough** of the CSS change, as question-and-answer pairs Rory can rehearse. Facts come from the real commits:
  - What changed: `static/style.css` with CSS variables, tag selectors, flexbox chips, striped tables and focus states; one `<link>` per template via `url_for('static', ...)`; the Required/Optional placeholders on the employee form.
  - Why: no Flask or HTML structure changes, with a low risk of regressions.
  - How it works: the browser fetches the CSS, and selectors match existing tags.
  - Trade-offs: tag selectors are fast to apply but global, with no classes yet; the duplicated `<head>` is solved by step 2's `base.html`.
  - What I'd do next, and what I learned.
- **Epic: "Modern manager UI without frameworks"**:
  - Story 1, CSS, marked Done, with its confirmation tests.
  - Stories for UI_PLAN steps 2 to 6: base layout, confirm-before-delete, table search, sortable columns, flash messages, one page per entity, `/api/employees` with `fetch`, and the other entities.
  - Each story uses the full format above, with estimates and MoSCoW.
  - INVEST notes where a step is too big. For example, step 6 is an epic, so split it per entity.
- Tick the plan in `docs/UI_PLAN.md` to point to the epic. Its steps stay as they are.

## Part 2: Guided learning in the vault (`guided_learning/`)
- `00-how-i-learn.md`, the method and the loop. **Learn**, the concept card: What, Why use it, How to use it, When to use it (and when not to), Trade-offs, and tools and frameworks. Then **Practice**, a tiny exercise outside the project. Then **Apply**, a concrete change in AirportDB with acceptance criteria. Then **Teach**, explaining it back plus interview questions. Then **Recap**, written by Rory after applying, plus a checklist of each stage done.
- `_template-concept.md`: a blank copy of that structure for future concepts.
- `01-quality-attributes-map.md`: Rory's pasted list, in three tiers (go deep, discuss, defer). Each attribute gets a one-line meaning, what it trades off, and where it shows up in AirportDB. It links to the concept notes and states that caching, load balancing and replication are "defer"-tier topics being learned early on purpose.
- Three concept notes, each filled in for Learn, Practice, Apply and Teach. Recap stays blank for Rory.
  - `caching.md` (scalability and performance):
    - Cover cache-aside, TTLs, invalidation and stale reads.
    - Tools: `functools.lru_cache`, Flask-Caching and Redis.
    - Apply: cache `get_airplane_models()` and `get_faa_tests()` in `manager_app.py`, invalidate on add, update and delete, and add Redis in `docker-compose.yml`.
  - `load-balancing.md` (reliability and scalability):
    - Cover round-robin vs least-connections, health checks, and stateless apps vs sticky sessions.
    - Tools: Nginx and HAProxy.
    - Apply: run 2 `app` replicas behind Nginx in compose. This exposes a real bug: `SECRET_KEY = os.urandom(24)` differs per replica and logs users out. The fix is a shared key from an environment variable, which is the teaching moment.
  - `replication.md` (reliability and read scaling):
    - Cover primary and replica, sync vs async, replication lag, and read-your-writes.
    - Tools: Postgres streaming replication.
    - Apply: add a read replica to compose and route the read-only `get_*` helpers to it, so you see lag on add-then-list.
- Every Apply section links to its story in the production roadmap, so learning and building are the same work.

## Part 3: Production roadmap in the repo
> **Updated 2026-12-08:** Part 3 is replaced by [ROADMAP_EPICS.md](ROADMAP_EPICS.md), which has 5 epics with 3 stories each, following the stack HTML + CSS → JS + AJAX (Flask) → Spring Boot → React + MUI → EC2. The list below is kept for reference.

New file `docs/PRODUCTION_ROADMAP.md`. It uses the same story format, ordered so each epic unblocks the next, and Rory builds it. Each story names the quality attribute and the vault note it practises. Epics:
1. **Foundation: modularity and testability.**
   - Split `manager_app.py` into Flask blueprints plus a data-access (repository) layer.
   - Stable `SECRET_KEY` from the environment.
   - Fix silent failures: duplicate SSN, `print`-only errors, and `get_employees` `UnboundLocalError`.
2. **Testing.**
   - pytest unit tests for helpers such as `hash_password` and `parse_float`.
   - **Integration tests** against a real Postgres, from a compose or CI service container, for the stored procedures `raise_salary`, `add_new_airplane` and `record_test_event`, and for routes through the Flask test client.
   - Coverage report.
3. **CI/CD.**
   - A GitHub Actions workflow with lint (ruff), unit tests, integration tests with a Postgres service, and a Docker image build.
   - Branch protection.
   - CD: publish the image to GHCR and deploy to one host (for example Render, Fly.io or AWS ECS), with environment secrets.
   - This depends on merging `learn-docker`.
4. **Observability.**
   - Structured JSON logging with request IDs.
   - `/healthz` and `/readyz` endpoints, used by the compose healthcheck and the load balancer.
   - Prometheus metrics (request count, latency, DB errors) plus Grafana in compose.
   - Error tracking (Sentry, optional).
5. **Security basics.**
   - Replace unsalted SHA-256 with bcrypt or argon2 password hashing.
   - CSRF protection and secure cookie flags.
   - Input validation.
   - Secrets only from the environment.
   - Dependency scanning in CI.
6. **Production runtime.**
   - Gunicorn instead of the Flask development server.
   - Connection pooling.
   - Versioned DB migrations.
   - Config per environment.
7. **Scale (ties to the learning notes).** Caching, load balancing and the read replica, as in Part 2's Apply sections.
8. **Portfolio polish.**
   - README with an architecture diagram.
   - ADRs for key decisions.
   - A JSON API with OpenAPI docs.
   - A demo deploy link.
   - A "talking points" section for interviews.

It closes with a short "what makes this production-level for a backend role" summary and a suggested order: 1, 2, 3, 4, 5, 6, then 7 and 8.

## Critical files
- Repo, new: `docs/UI_EPIC.md` and `docs/PRODUCTION_ROADMAP.md`.
- Repo, edited: `docs/UI_PLAN.md` (a link to the epic).
- Vault, new: `guided_learning/00-how-i-learn.md`, `_template-concept.md`, `01-quality-attributes-map.md`, `caching.md`, `load-balancing.md`, `replication.md`.
- Read for facts and citations: `static/style.css`, `templates/*.html`, `manager_app.py`, `docker-compose.yml` (on `learn-docker`), and the vault's `swe-concepts/03-requirements-engineering.md` and `09-coupling-cohesion.md`.

## Verification
- Every story has Card, Conversation, Confirmation, Estimate, Priority and an INVEST note. Definitions cite `[[03-requirements-engineering]]`.
- Facts in the interview section match `git show 2a3fcaa 4d045cc`.
- The vault notes open in OpenKnowledge: frontmatter parses, and the `[[links]]` resolve to existing notes or deliberate stubs (`mcp__open-knowledge__links` or `lint`).
- Each Apply section names a real file or function in AirportDB and links to a roadmap story.
- No code changes in the repo. `git status` shows only docs on the new branch.
