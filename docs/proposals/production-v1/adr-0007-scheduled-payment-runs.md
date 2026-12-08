# ADR 0007: Run payments from a scheduled command, one community at a time

**Status:** Proposed (DRAFT prepared by Claude Code for team review). Supersedes the production part
of ADR 0006: `POST /payment-runs` stays, for local demo only. Details in
`NFR-4-scheduled-runs.md`.

## Context

ADR 0006 exposed the payment run as `POST /payment-runs`, only in `DEMO_MODE`, covering every
community, with a client-chosen `today`. It named the cost: "In demo mode a manager of one community
can start a run that charges every community … must be replaced by a scheduled job or a
community-scoped run before real use", and "`DEMO_MODE` must never be on in production". The
command S-6 D19 describes, `python -m app.run_payments`, was never built.

The production-readiness review makes this P0 (NFR-4): a scheduled daily run, one community at a
time; DEMO_MODE and `today` impossible in production; a run for one community never charges another.

## Options

| Option | DI | PI | R | Notes |
|---|---|---|---|---|
| Keep `POST /payment-runs` and allow it in production for managers | 0 a client can choose `today` | − one manager triggers every community | + | Contradicts ADR 0006's own consequences and NFR-4 |
| Scheduled command, all communities in one run, one global lock | + INV-15 lock reused | 0 no person can trigger it, but one community's stop (D31) halts the rest | + | Smallest change; no change to mutation-tested code |
| **Scheduled command, one community at a time (`run_due_payments(today, community_id)`), per-community lock plus a shared global lock, start-up check refusing DEMO_MODE in production** | + each community's run serialized; demo and real runs exclude each other | + a run touches only its community's units | + date from the server clock only | ADR 0006's third option ("A run scoped to one community"); changes `run_due_payments`, `due_schedules` and `pending_payments`, which are mutation-tested |
| Per-community API endpoint for managers, triggered by the scheduler over HTTP | + | 0 adds an attack surface for a job no person needs | 0 | Needs service credentials before NFR-1 |

Quality attributes as in ADR 0001: DI = data integrity, PI = privacy and isolation, R = reproducibility.

## Decision

Proposed: the third option.
- Build `python -m app.run_payments [--community ID]`; a scheduler runs it once a day.
- Add an optional `community_id` to `run_due_payments`, `db.due_schedules` and
  `db.pending_payments`; `None` keeps today's behaviour for D36 and existing tests.
- Each community run takes a shared hold on the existing run key and an exclusive per-community key
  (S-6 D32 mechanism); the demo run keeps its exclusive run key.
- Add `ENVIRONMENT`; `settings.check_startup()` refuses DEMO_MODE (and, proposed, PROCESSOR `fake`)
  when it is `production`, in both the API and the command.
- Keep `POST /payment-runs` unchanged for local demo.

Open for the team: exit codes 1 and 3; whether to refuse `fake` in production; the scheduler
product and time; whether a `locked` community is retried the same day.

**Decided by:** TO BE NAMED BY THE TEAM.

## Consequences

- **Easier:**
  - Real runs need no person and no endpoint; no client chooses the date (INV-47).
  - A run for one community cannot charge another (INV-44); one community's stop does not halt the
    others.
  - Demo mode cannot reach production (INV-46).
- **Harder, and the later cost:**
  - Mutation-tested functions change; the mutation run must be repeated and must not lose score.
  - Two lock key spaces to reason about (INV-45).
  - Deployment needs a scheduler and alerting on the exit code (NFR-9).
  - The D26 replay is still not unit-locked and the D35 residual duplicate-charge risk remains;
    per-community locking does not remove them.
  - Until NFR-3, production runs leave charges `Pending`.
