# ADR-0009: The JSON URLs are a stable contract across backends

- **Status:** Accepted
- **Date:** 2026-12-08
- **Deciders:** Rory Brown
- **Epic:** 2 to 4

## Context
The same API is first built in Flask (Epic 2), re-implemented in Spring Boot (Epic 3), and consumed by plain JavaScript and later React.

## Considered options
1. **Design the API fresh in Spring Boot.** Pros: no inherited mistakes. Cons: every frontend page is rewritten at the same time as the backend.
2. **Freeze the URLs and JSON shapes built in Epic 2.** Pros: the frontend switches backends by changing one setting; each resource can move on its own. Cons: Epic 2 design mistakes are costly to fix later.
3. **Version the API from day one (`/api/v1`).** Pros: room to evolve. Cons: premature for a single client.

## Decision
The URLs and JSON shapes defined in Epic 2 are kept exactly by Spring Boot and reused by React. The base URL lives in one setting (`API_BASE` in `api.js`). A breaking change needs a new version path.

## Consequences
- **Good:** backends and frontends swap without rewrites.
- **Bad:** the Epic 2 contract must be written down carefully (`docs/API.md`) and tested by `curl` before Epic 3 copies it.
- **Follow-ups:** one error shape (RFC 7807 problem JSON), defined in the [TSD](../tsd.md).

## Links
[tsd.md](../tsd.md), [swebok/03-design.md](../swebok/03-design.md)

## Update, 2026-12-31
The order changed, and the decision stands. The contract is written in `docs/API.md` at the start of Sprint 2 and built directly in Spring Boot, with no Flask JSON API first. Plain JavaScript (Sprint 3) and React (Sprint 4) then use the same URLs and JSON. Where this record says "Epic 2" for the contract, read "Sprint 2".
