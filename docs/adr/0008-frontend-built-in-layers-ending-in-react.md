# ADR-0008: Build the frontend in layers, ending in React and Material UI

- **Status:** Accepted
- **Date:** 2026-12-08
- **Deciders:** Rory Brown
- **Epic:** 1 to 4

## Context
The goal is to learn each layer properly. Jumping to React first would hide HTML, CSS, the DOM and HTTP behind a framework.

## Considered options
1. **React now.** Pros: modern from day one. Cons: framework magic over unfamiliar basics, and a big first step.
2. **Layers: HTML + CSS, then plain JavaScript with `fetch`, then React + Vite + MUI.** Pros: each step adds one idea to a working app; the JSON API built along the way is reused by React. Cons: some pages are written twice (Jinja, then plain JS, then React).
3. **Stay on server-rendered pages with HTMX.** Pros: little JavaScript. Cons: it doesn't practise the SPA and REST skills.

## Decision
Build in layers: HTML + CSS (Epic 1), plain JavaScript with AJAX (Epic 2), React with Vite, Yarn and Material UI (Epic 4). Plain JavaScript, not TypeScript, for now. The Swing app is dropped once technicians have a web page.

## Consequences
- **Good:** every layer is understood before the next is added.
- **Bad:** deliberate rework. Each old page is deleted only after its replacement passes the same acceptance checks.
- **Follow-ups:** revisit TypeScript after Epic 4.

## Links
[ROADMAP_EPICS.md](../ROADMAP_EPICS.md), [guides/EPIC1_HOWTO.md](../guides/EPIC1_HOWTO.md)

## Update, 2026-12-31
The layers stay the same, but the Spring Boot API now comes before plain JavaScript. Both frontends call Spring Boot. See the sprint table in [ROADMAP_EPICS.md](../ROADMAP_EPICS.md).
