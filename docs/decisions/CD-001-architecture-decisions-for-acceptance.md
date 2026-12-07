# CD-001: Architecture decisions for Sandeep Garg to accept

| Field | Value |
|---|---|
| Status | **ACCEPTED** by Sandeep Garg (architecture lead), offline, as reported by Gustavo Abreu on 2026-12-07: every item accepted as proposed |
| Requested by | Gustavo Abreu (project lead), 2026-12-07 |
| Prepared by | Claude Code (Claude Opus 5.5), patch AGENT-33. The agent prepared the options; it decides nothing |
| Affects | `docs/design/S-6.md` D32, D36–D38; `docs/backend-design.md` §4 and INV-15/INV-17; ADRs 0001–0006 |
| Blocks | Phase 3 (the locked API tests in `tests/api/`) and Phase 5 tasks 5–7. Tests locked on an undecided contract would have to be hand-edited later (handout 4e) |

## Why this needs your acceptance

The ADRs in `docs/adr/` say "Decided by: Sandeep Garg (architecture lead), as stated by Gustavo
Abreu on 2026-12-07". You have not yet confirmed them. S-6 D36 and D37 were also written with
recommended options for four details that the team never confirmed.

The handout (3b) requires each ADR to say who decided, and it says the choice is the team's, not
the agent's. Until you accept or change these, the contract cannot be locked.

## CD-1 (critical): who can start a payment run, and for what

**The decision.** `POST /payment-runs` (S-6 D36, ADR 0006) is the only route that charges money.
How far should it reach, and who may call it?

**Why it is critical.** It touches both of our top quality attributes at once:
- **Data integrity:** it charges cards, and a client-chosen `today` can charge a month early.
- **Privacy and isolation:** `run_due_payments` covers every community, so a manager of one HOA
  could trigger charges in another.

| Option | Data integrity | Privacy and isolation | Reproducibility | Cost |
|---|---|---|---|---|
| **A. As drafted (recommended for the course release):** the route exists only when `DEMO_MODE` is on; any community manager may call it; it runs every community; an optional `today` is accepted; an advisory lock gives 409 to a second concurrent run | + one run at a time (INV-15) | − a manager of one community can start charges for all (demo only) | + simple to demo and test | Small: tasks 4 and 6 as planned |
| B. A community-scoped run: `POST /communities/{id}/payment-runs`, only for a manager of that community; `today` only in demo mode | + | + no cross-community reach | 0 | Larger: `run_due_payments`, `db.due_schedules` and `db.pending_payments` gain a community filter. That logic was mutation-tested in M2, so the regression and mutation work must be redone |
| C. No run endpoint: the run stays a job or CLI; API tests trigger it in-process and check results over HTTP | + | + | 0 | Reverses G-2 ("Add API endpoints"): AC-19 to AC-22 get no HTTP trigger and no page flow (handout 4b, 5d) |

**Recommendation: A**, with these safeguards written into S-6 D36 and ADR 0006:
- `DEMO_MODE` is off by default and must never be on in production;
- the README and the talk say the run is a demo control;
- ADR 0006 records the cross-community reach as an accepted residual risk.

**Choose B** if you think the cross-community reach is unacceptable even for a demo.

## CD-2: confirm ADRs 0001–0006 and that they are yours

| ADR | Decision recorded |
|---|---|
| 0001 | PostgreSQL with psycopg 3, no ORM |
| 0002 | Hidden records return 404, exactly like missing ones |
| 0003 | Save each attempt as Pending with an idempotency key before charging |
| 0004 | Typed request models, validated inside a dependency after the 401 and 404 checks |
| 0005 | React + Vite page served by FastAPI at `/app/`, with a dev proxy and no CORS |
| 0006 | Payment run (demo only) and manual payments over the API, as decided in CD-1 |

For each, confirm that the options, the choice and the consequences match your reasoning, or
mark what to change. If an ADR was not your decision, say whose it was: the ADR must name the
person who really decided.

## CD-3: the status code when a community has no dues set (manual payment, S-6 D37)

| Option | Meaning |
|---|---|
| **409 "Dues are not set" (recommended)** | The request is well-formed, but the community's state does not allow it. This matches the other 409s for the same endpoint |
| 422 "Dues are not set" | Treats the missing setting like a validation error, although nothing in the body is wrong |

## CD-4: wording of the new error messages

These are proposed in S-6 D36 and D37 and copied into `docs/backend-design.md` §4. Tests will
assert them exactly, so they cannot change after the lock without a hand edit.

- `409 "Payment run already in progress"`
- `422 "Invalid date"`
- `500 "Internal server error"`
- `422 "Invalid billing month"`
- `409 "Payment already recorded"`
- `409 "Scheduled payment is pending"`
- `409 "Dues are not set"`

## Not for you to decide here (team or project lead)

- **G-3:** may tests of existing behaviour already pass in `evidence/final/api-red.txt`? Test lead
  (Kundan Singh).
- **G-5:** what the agent is allowed to do in the final milestone (CLAUDE.md, the
  `.claude/settings.json` allow list). Project lead (Gustavo Abreu).

## Acceptance

Fill this in yourself, commit it, and add a ledger entry in your own words that names you.

| Item | Accept as proposed | Accept with changes (write them) | Reject (reason) |
|---|---|---|---|
| CD-1 (critical) | [x] A | [ ] B / C / other: | [ ] |
| CD-2 ADRs 0001–0006 | [x] | [ ] | [ ] |
| CD-3 | [x] 409 | [ ] 422 | [ ] |
| CD-4 | [x] | [ ] | [ ] |

Signed: not signed in the repository. Sandeep Garg accepted every item offline; Gustavo Abreu
reported the acceptance to the agent and recorded it on 2026-12-07 (LEDGER Entry 93). Sandeep
may add his own signature or a ledger note later.

**After acceptance:** if anything changes, the order is S-6 D36/D37 first, then
`docs/backend-design.md`, then the ADRs, then tests and code (AGENTS.md "API contract rule").
Change this file's Status to ACCEPTED or REJECTED.
