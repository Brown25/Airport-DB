# ADR-0005: JWT authentication and BCrypt passwords

- **Status:** Accepted
- **Date:** 2026-12-08
- **Deciders:** Rory Brown
- **Epic:** 3

## Context
Login today is an unsalted SHA-256 comparison and a Flask session cookie, for managers only. The target has three roles (Manager, Technician, ATC) and an API consumed by a separate frontend.

## Considered options
1. **Keep server sessions.** Pros: simple, works with Flask today. Cons: session state on the server, awkward for a separate API and frontend.
2. **JWT issued by the API.** Pros: stateless, carries the role, fits a REST API. Cons: revocation is harder, and storing the token in the browser needs care (XSS versus CSRF).
3. **Managed identity (for example Amazon Cognito).** Pros: offloads password handling. Cons: more AWS setup, and the design keeps one EC2 instance.

## Decision
`POST /api/auth/login` returns a short-lived JWT (role inside). A Spring Security filter checks it on every call. Passwords move to BCrypt; each user is re-hashed from SHA-256 at their next login, so nobody has to reset.

## Consequences
- **Good:** the roles are enforced in one filter, and legacy passwords migrate quietly.
- **Bad:** token storage and expiry must be handled in the frontend. The signing key must come from the environment, never the repo.
- **Follow-ups:** decide token storage in the TSD; separate `login_id` from SSN (planned).

## Links
[swebok/07-maintenance.md](../swebok/07-maintenance.md) (M-5), [tsd.md](../tsd.md)
