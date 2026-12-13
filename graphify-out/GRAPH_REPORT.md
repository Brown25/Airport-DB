# Graph Report - Airport-DB  (2026-12-08)

## Corpus Check
- 24 files · ~30,671 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 1, .jar 1)

## Summary
- 288 nodes · 401 edges · 19 communities (17 shown, 2 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 16 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ab240cdf`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AirplaneTestApp
- Project Overview – AirportDB
- manager_app.py
- System Design
- AirportDB roadmap: 5 epics, 3 stories each
- AirplaneTestApp.java
- AirportDB – Airport Management System
- AirportDB roadmap: 5 epics, 3 stories each
- 4. Software Construction
- 2.4 Architecture decision records
- hashlib
- Plan: UI epic, guided learning notes, and production roadmap
- 6. Software Engineering Operations
- 3. Software Design
- Airport app: tech stack and epics
- 1. Software Requirements (SRS)
- 5. Software Testing
- Airport app: tech stack and epics
- Plan: UI epic, guided learning notes, and production roadmap

## God Nodes (most connected - your core abstractions)
1. `login_required()` - 19 edges
2. `AirplaneTestApp` - 18 edges
3. `AirportDB roadmap: 5 epics, 3 stories each` - 11 edges
4. `6. Software Engineering Operations` - 11 edges
5. `AirportDB roadmap: 5 epics, 3 stories each` - 11 edges
6. `parse_float()` - 10 edges
7. `2.4 Architecture decision records` - 10 edges
8. `get_employees()` - 9 edges
9. `get_airplane_models()` - 9 edges
10. `1. Software Requirements (SRS)` - 9 edges

## Surprising Connections (you probably didn't know these)
- `5. Known limitations and improvements` --references--> `get_employees()`  [INFERRED]
  docs/SYSTEM_DESIGN.md → manager_app.py
- `Part 3: Production roadmap in the repo` --references--> `parse_float()`  [INFERRED]
  compare/3-EPICS_AND_ROADMAP_PLAN.md → manager_app.py
- `Part 3: Production roadmap in the repo` --references--> `parse_float()`  [INFERRED]
  docs/EPICS_AND_ROADMAP_PLAN.md → manager_app.py
- `Part 3: Production roadmap in the repo` --references--> `get_employees()`  [INFERRED]
  compare/3-EPICS_AND_ROADMAP_PLAN.md → manager_app.py
- `7.2 Backlog from the code review` --references--> `get_employees()`  [INFERRED]
  design/airport-db-swebok/07-maintenance.md → manager_app.py

## Import Cycles
- None detected.

## Communities (19 total, 2 thin omitted)

### Community 1 - "Project Overview – AirportDB"
Cohesion: 0.15
Nodes (13): Components, Goals, Goals, Goals, Part 1: Database (PostgreSQL), Part 2: Manager web application (Python + Flask + ODBC), Part 3: Airplane test application (Java + JDBC), Project Overview – AirportDB (+5 more)

### Community 2 - "manager_app.py"
Cohesion: 0.16
Nodes (33): Part 2: Guided learning in the vault (`guided_learning/`), Part 3: Production roadmap in the repo, 7.2 Backlog from the code review, Part 2: Guided learning in the vault (`guided_learning/`), Part 3: Production roadmap in the repo, airplane_add(), airplane_delete(), airplane_update() (+25 more)

### Community 3 - "System Design"
Cohesion: 0.18
Nodes (11): 1. Requirements, 2.1 Manager login (web), 2.2 Typical CRUD request (web), 2.3 Technician records a test (desktop), 2. Key flows, 3. Design decisions, 4. Data integrity summary, 5. Known limitations and improvements (+3 more)

### Community 4 - "AirportDB roadmap: 5 epics, 3 stories each"
Cohesion: 0.07
Nodes (26): AirportDB roadmap: 5 epics, 3 stories each, Epic 1: HTML and CSS (Flask, no JavaScript), Epic 2: JavaScript and AJAX (still Flask), Epic 3: Java Spring Boot REST API, Epic 4: React and Material UI, Epic 5: Ship it (tests, CI/CD and EC2), How each iteration runs, Open questions (+18 more)

### Community 5 - "AirplaneTestApp.java"
Cohesion: 0.12
Nodes (9): 1. Overview, 2.1 DB module: `create_database.sql`, 2.2 Python module: `manager_app.py` + `templates/`, 2.3 Java module: `AirplaneTestApp.java`, 2. Module trees, 3. Data model, 4. Connectivity stack, 5. Deployment view (+1 more)

### Community 6 - "AirportDB – Airport Management System"
Cohesion: 0.20
Nodes (10): 1. Create the database, 2. Seed a manager and a technician, 3. Run the manager web app (Python), 4. Run the airplane test app (Java), AirportDB – Airport Management System, Configuration, Prerequisites (macOS / Homebrew), Quick start (+2 more)

### Community 7 - "AirportDB roadmap: 5 epics, 3 stories each"
Cohesion: 0.08
Nodes (26): AirportDB roadmap: 5 epics, 3 stories each, Epic 1: HTML and CSS (Flask, no JavaScript), Epic 2: JavaScript and AJAX (still Flask), Epic 3: Java Spring Boot REST API, Epic 4: React and Material UI, Epic 5: Ship it (tests, CI/CD and EC2), How each iteration runs, Open questions (+18 more)

### Community 8 - "4. Software Construction"
Cohesion: 0.09
Nodes (17): 4.1 Repository layout, 4.2 Coding standards, 4.3 Configuration and secrets, 4.4 Version control workflow, 4.5 Pull request template, 4.6 Code review checklist, 4.7 Debugging and integration practice, 4.8 Local development (+9 more)

### Community 9 - "2.4 Architecture decision records"
Cohesion: 0.12
Nodes (16): 2.1 Current architecture [Current], 2.2 Target architecture [Planned], 2.3 Architecture by epic, 2.4 Architecture decision records, 2.5 Quality attribute strategy, 2.6 Migration path, 2. Software Architecture, ADR-001: Keep PostgreSQL as the only data store (+8 more)

### Community 11 - "Plan: UI epic, guided learning notes, and production roadmap"
Cohesion: 0.14
Nodes (11): Context, Critical files, Part 1: UI work in the repo, Plan: UI epic, guided learning notes, and production roadmap, Verification, Where things go, Goal, Later (optional) (+3 more)

### Community 12 - "6. Software Engineering Operations"
Cohesion: 0.18
Nodes (11): 6.10 Cost control, 6.1 Environments, 6.2 Build and deploy pipeline (GitHub Actions), 6.3 EC2 setup, 6.4 Configuration management, 6.5 Monitoring and alerting, 6.6 Backup and recovery, 6.7 Security operations (+3 more)

### Community 13 - "3. Software Design"
Cohesion: 0.20
Nodes (9): 3.1 Database design [Current], 3.2 API contract [Planned], 3.3 Component design [Planned], 3.4 Design principles and patterns, 3.5 Security design, 3.6 UI design, 3. Software Design, ATC schedule [Planned] (+1 more)

### Community 14 - "Airport app: tech stack and epics"
Cohesion: 0.22
Nodes (8): Airport app: tech stack and epics, Epic 1: HTML + CSS, Epic 2: Plain JavaScript + AJAX (still Flask), Epic 3: Java Spring Boot REST API, Epic 4: React + Material UI, Epic 5: Tests and EC2, Open questions, Tech stack, by the epic it arrives in

### Community 15 - "1. Software Requirements (SRS)"
Cohesion: 0.22
Nodes (9): 1.1 Purpose and scope, 1.2 Stakeholders, 1.3 Functional requirements, 1.4 Non-functional requirements, 1.5 User stories, 1.6 Use cases, 1.7 Acceptance criteria (examples), 1.8 Constraints and assumptions (+1 more)

### Community 16 - "5. Software Testing"
Cohesion: 0.22
Nodes (9): 5.1 Strategy, 5.2 Levels, 5.3 Priority test cases (first 14), 5.4 Regression tests for known defects, 5.5 Test data, 5.6 Entry and exit criteria, 5.7 Defect process, 5.8 CI integration (+1 more)

### Community 17 - "Airport app: tech stack and epics"
Cohesion: 0.22
Nodes (8): Airport app: tech stack and epics, Epic 1: HTML + CSS, Epic 2: Plain JavaScript + AJAX (still Flask), Epic 3: Java Spring Boot REST API, Epic 4: React + Material UI, Epic 5: Tests and EC2, Open questions, Tech stack, by the epic it arrives in

### Community 18 - "Plan: UI epic, guided learning notes, and production roadmap"
Cohesion: 0.29
Nodes (6): Context, Critical files, Part 1: UI work in the repo, Plan: UI epic, guided learning notes, and production roadmap, Verification, Where things go

## Knowledge Gaps
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `7. Software Maintenance` connect `4. Software Construction` to `manager_app.py`?**
  _High betweenness centrality (0.323) - this node is a cross-community bridge._
- **Should `AirportDB roadmap: 5 epics, 3 stories each` be split into smaller, more focused modules?**
  _Cohesion score 0.07407407407407407 - nodes in this community are weakly interconnected._
- **Why does `7.2 Backlog from the code review` connect `manager_app.py` to `4. Software Construction`?**
  _High betweenness centrality (0.314) - this node is a cross-community bridge._
- **Should `AirplaneTestApp.java` be split into smaller, more focused modules?**
  _Cohesion score 0.12280701754385964 - nodes in this community are weakly interconnected._
- **Why does `get_employees()` connect `manager_app.py` to `System Design`?**
  _High betweenness centrality (0.216) - this node is a cross-community bridge._
- **Should `AirportDB roadmap: 5 epics, 3 stories each` be split into smaller, more focused modules?**
  _Cohesion score 0.07692307692307693 - nodes in this community are weakly interconnected._
- **Should `4. Software Construction` be split into smaller, more focused modules?**
  _Cohesion score 0.08695652173913043 - nodes in this community are weakly interconnected._