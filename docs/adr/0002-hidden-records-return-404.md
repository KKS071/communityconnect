# ADR 0002: Hidden records return 404, exactly like missing ones

**Status:** accepted (Milestone 1, S-1 D3; extended to S-6 D7, D8, D36 and D37).

## Context

Residents, board members, managers and admins share one API. Many records belong to someone
else: a neighbor's request, another unit's payments, another community. If the API answered
"forbidden" for records that exist and "not found" for records that do not, any caller could
discover which ids exist, and so how many requests or payments a community has. Interviews showed
real leaks of board-only material (backlog E-5 and E-20).

## Options

| Option | DI | PI | R | Notes |
|---|---|---|---|---|
| 403 for hidden, 404 for missing | 0 | − leaks existence | 0 | Conventional, but discloses ids |
| **404 `{"detail": "Not found"}` for both, with an identical body** | 0 | + nothing to tell them apart | + one rule to test | Callers cannot learn whether a record exists |
| 200 with an empty or filtered result | 0 | + no leak | − ambiguous for single-record reads | Hides errors from legitimate callers |

## Decision

Any record or community the caller may not see returns `404 {"detail": "Not found"}`, exactly as
an id that does not exist. Role and membership are decided only in `app/access.py`. Endpoints
never query `memberships` themselves (AGENTS.md; INV-2).

**Decided by:** Sandeep Garg (architecture lead), as stated by Gustavo Abreu on 2026-12-07.

## Consequences

- **Easier:**
  - One uniform rule to implement and test (INV-2). A hidden record and a missing one are
    indistinguishable in status and body.
- **Harder, and the later cost:**
  - Legitimate users get a plain "Not found" when they lack a role, for example a board member on
    the payments list (OQ4). Support has to explain it.
  - Debugging access problems needs server-side knowledge.
  - Every new endpoint must follow the same check order (`docs/backend-design.md` §5), or it can
    leak existence through a different status, such as a 422 sent before the 404.
