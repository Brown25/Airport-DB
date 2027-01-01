# AirportDB Product Requirements (PRD)

The product view: who it is for, why it exists, and what "done" looks like. Detailed requirements are in [swebok/01-requirements.md](swebok/01-requirements.md). How it is built is in [tsd.md](tsd.md). Why it is built that way is in [adr/](adr/README.md).

## 1. Problem
An airport maintenance team tracks employees, airplane models, airplanes and FAA airworthiness tests. Today that happens through plain, unstyled Flask pages for managers and a separate Java Swing desktop app for technicians. The Swing app writes to the database directly and skips the rules in `record_test_event`, so bad scores can reach the record. There is no runway scheduling, no reports and no automated tests.

A second goal sits beside the product one: the owner is building AirportDB to **learn each layer of a modern backend stack** and to show it in a portfolio. That makes the *order of delivery* part of the product (see section 6).

## 2. Users
| User | Main job |
|---|---|
| Manager | Maintain people, models, airplanes and test definitions. See results and reports. |
| Technician | Record an airworthiness test quickly and correctly, from a browser. |
| ATC controller | Schedule takeoffs and landings, only for airworthy airplanes. |
| Compliance / auditor | Rely on test history being complete and never silently lost. |
| Owner / developer | Learn, and show working, tested, deployed software. |

## 3. Goals
1. One web app for all three roles, with the rules enforced in one place.
2. Test history that cannot be lost by accident.
3. Only airworthy airplanes can be scheduled.
4. A modern, responsive UI that works on a phone.
5. A tested, documented, live-deployed system.

## 4. Non-goals
- Real FAA integration, payments, notifications, multi-airport or multi-tenant support.
- High availability. One server, best effort (ADR-0006).
- A public sign-up. Accounts are created by managers.
- Native mobile apps.

## 5. Scope by epic
Epics are not built in number order. The sprint table in [ROADMAP_EPICS.md](ROADMAP_EPICS.md) sets the order, and Spring Boot comes before JavaScript.

| Epic | Outcome | Value to a user |
|---|---|---|
| 1. HTML + CSS | Shared layout, nav, consistent forms and tables, dashboard cards, phone layout | Easier to find and enter data |
| 2. Plain JS + AJAX | Pages update without reloading, live search, sort. The JSON API contract is defined | Faster work, and the API exists |
| 3. Spring Boot + JWT | REST API with roles; technicians and ATC can log in; test rules enforced; Flask becomes the ATC and reports side service | Rules enforced for everyone, safe scheduling |
| 4. React + Material UI | One single-page app with pages per role, reports and ATC schedule | Modern UI per role |
| 5. Quality and deploy | Automated tests, CI/CD, EC2 hosting, backups, monitoring | Reliable and live |

Story-level detail and acceptance checks: [ROADMAP_EPICS.md](ROADMAP_EPICS.md).

## 6. Delivery approach
One small feature per branch (GitFlow, ADR-0011). Each story is planned, approved, built by the owner by hand (guides in [guides/](guides/EPIC1_HOWTO.md)), tested locally, then merged. Each epic ends in a tagged release.

## 7. Success metrics
| Metric | Target |
|---|---|
| Epic 1 acceptance checks | All 3 stories pass, on desktop and at 375 px |
| Rule enforcement | 0 test events stored with a score outside 0 to max (checked by test) |
| Data safety | Deleting an airplane with test history is blocked with a clear message |
| Performance | Typical page or API response under 500 ms |
| Quality | Service-layer coverage at least 70%, CI green on every PR |
| Delivery | Live URL over HTTPS, restore from backup rehearsed once |

## 8. Risks and open questions
| Risk | Mitigation |
|---|---|
| Scope is large for a solo learner | Small stories, each independently shippable; Epics 4 and 5 may shrink |
| Epic 2 API mistakes are costly later (ADR-0009) | Write the contract down at the start of Sprint 2 and check it with `curl` and Postman |
| Two backends and two languages in production | Flask listens on localhost only; Spring Boot is the sole public API |
| Secrets in code today | Move to environment variables; Epic 5 secret handling |
| Open: token storage in the browser (memory vs cookie) | Decide in Epic 3 (see TSD section 5) |
| Open: Spring Boot version | Confirm when the project is generated |
