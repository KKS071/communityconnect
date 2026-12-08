# ADR 0005: A React + Vite page, served by FastAPI under /app/, with a dev proxy

**Status:** accepted (final milestone; S-1 FA-1, S-6 D10 amended).

## Context

The final milestone needs a page that runs both stories end to end, from the page through the API
to the database (handout 5). CommunityConnect was API-only.

S-1 D21 requires `404 {"detail": "Not found"}` for unknown paths and adds no CORS. There is no
sign-in: the caller is the `X-User-Id` header (S-1 D1). Frontend logic needs its own tests and an
80 % coverage gate (handout 6a). The page must start with the rest of the system from one command
(handout 7).

## Options

| Option | DI | PI | R | Notes |
|---|---|---|---|---|
| Static HTML + vanilla JS served by FastAPI | 0 | + same origin, no CORS | + no npm packages | Least effort; less realistic UI |
| **React + Vite; built bundle served by FastAPI at `/app/`; Vite dev proxy in development** | 0 | + same origin in production, no CORS, no catch-all at `/` | − Node and npm packages, a lockfile, a build step | Realistic, testable page (Vitest) |
| React on its own origin, with CORS on the API | 0 | − CORS widens who can call the API from a browser | − two servers to start | Breaks S-1 D21 "no CORS" |

## Decision

Build the page with React and Vite in `web/`. `web/src/api/data.js` is the only module that talks
to the API. In production FastAPI serves `web/dist` at `/app/` with `StaticFiles` (no route at
`/`, so D21 holds). In development the Vite dev server forwards API paths to `:8000`. A user
selector sets `X-User-Id`. Frontend tests use Vitest with a lines threshold of 80 %.

**Decided by:** Sandeep Garg (architecture lead), as stated by Gustavo Abreu on 2026-12-07. The
gate choice G-1 ("JS framework (React/Vite)") was entered by Gustavo Abreu in the Claude Code
session that day.

## Consequences

- **Easier:**
  - A realistic page for the demo.
  - Component and data-module tests.
  - No CORS and no new browser-facing origin.
- **Harder, and the later cost:**
  - A Node toolchain becomes a prerequisite (Vite needs Node ≥ 20.19 or ≥ 22.12; the lead has
    20.17).
  - New npm dependencies need team approval and a committed `package-lock.json`.
  - The fresh-clone check gets longer.
  - The user selector is not authentication and must never be mistaken for it.
