# ADR-0010: Nav bar for Areas, tab row for Add, Update and Delete

- **Status:** Accepted
- **Date:** 2026-12-09
- **Deciders:** Rory Brown
- **Epic:** 1 (Story 1.1)

## Context
The app has 7 Areas, and four of them (Employees, Models, Airplanes, FAA Tests) have three pages each (Add, Update, Delete), so 15 pages in all. A flat nav would need about 17 links. A UX rule of thumb applies: tabs suit views the user repeatedly looks at, dropdowns suit a one-off conscious choice.

## Considered options
1. **A. One nav item per Area plus a tab row inside the Area.** Pros: nine short nav items that fit a phone, the current Area and the current action are both visible, and Epic 2 just deletes the tab row. Cons: one small shared include to write.
2. **B. Hover dropdowns for the actions.** Pros: everything in the top bar. Cons: hover menus don't work on touch, the current action is hidden, and the CSS is thrown away in Epic 2.
3. **C. A flat nav with every link.** Pros: simplest code. Cons: about 17 links, wraps badly, and is rewritten in Epic 2.

## Decision
Use option A. Areas are nav items, Add | Update | Delete is a tab row (Delete styled as a danger tab), and form fields such as Role and Model stay dropdowns. The nav shows only when someone is logged in, so the login page extends the same base template.

## Consequences
- **Good:** it matches the domain (Area contains Pages), and works at phone width.
- **Bad:** a shared tab include to maintain until Epic 2 collapses the three pages into one.
- **Follow-ups:** Stories 1.1 to 1.3.

## Links
[mockups/nav-options.html](../mockups/nav-options.html), [ROADMAP_EPICS.md](../ROADMAP_EPICS.md)
