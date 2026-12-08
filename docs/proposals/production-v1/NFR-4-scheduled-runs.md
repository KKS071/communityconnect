# NFR-4 Scheduled payment runs, one community at a time: design doc

**Status:** DRAFT prepared by Claude Code for team review. Amends S-6 (D19, D32, D33, D36, D38) and
supersedes the production part of ADR 0006 through the draft ADR 0007. Not in force until the team
merges it.

## 1. Problem

Today a payment run exists only as `POST /payment-runs` with `DEMO_MODE` on (S-6 D36, ADR 0006). It
accepts a client-chosen `today` and covers every community, so a manager of one community can
charge all of them (ADR 0006 consequences; review gap "a demo run charges every community").
`python -m app.run_payments` (S-6 D19, D33) is not built.

Review requirement NFR-4 (P0): "A scheduled daily job (or the missing CLI) runs payments, one
community at a time; DEMO_MODE and the today field are impossible to turn on in production."
Acceptance: "Production config check fails start-up if DEMO_MODE is on; a run for one community
never charges another." Builds on INV-9, INV-11, INV-13, INV-15, ADR 0006.

## 2. Scope

- Build `python -m app.run_payments` (S-6 D19, D33): it runs each community in turn, or one named
  community, with today's UTC date.
- `run_due_payments` gains an optional community filter.
- A per-community run lock, compatible with the existing all-communities demo lock.
- A setting `ENVIRONMENT` and one start-up check used by the API and the command.
- A scheduler runs the command once a day. `POST /payment-runs` stays, for local demo only.

## 3. Non-goals

- No real processor (NFR-3). Until it exists, a production run with `stripe_test` leaves charges
  `Pending` (S-6 D20, D38); that is the expected outcome, not an error.
- No ACH charging (S-6 D34), no change to retries (D17, D35), no `today` override in the command.
- No choice of scheduler product here (D8 is for the team).

## 4. Interface

**Command:** `python -m app.run_payments [--community ID]`

| Case | Output (stdout, one line per community, ordered by id) | Exit |
|---|---|---|
| Every community ran | `community=ID charged=N failed=N skipped=N` | 0 |
| A community's run stopped (S-6 D31) | `community=ID error` (details to stderr); later communities still run | 1 |
| Config refused: `STRIPE_TEST_KEY` missing with `stripe_test` (D33), DEMO_MODE in production, unknown ENVIRONMENT, PROCESSOR `fake` in production | message on stderr, nothing runs | 2 |
| A community's lock was held by another run | `community=ID locked`; later communities still run | 3 (if no exit-1 case) |

- Without `--community`, the command runs every community whose `dues_amount_cents` is set, in
  id order. With `--community ID`, only that one; an unknown or dues-less id prints
  `community=ID not configured` and exits 2.
- The date is always `clock.now()` UTC (S-6 D19). There is no `--today`.

**API:** `POST /payment-runs` is unchanged (D36) but can exist only when `DEMO_MODE` is on **and**
`ENVIRONMENT` is not `production` (the start-up check refuses the combination, R4).

## 5. Data

No table changes. New setting `ENVIRONMENT` (§8 D5). The lock keys are constants in `app/db.py`.

## 6. Rules

- **R1 (invariant):** A run for community C reads, creates, charges and replays only Payments of
  units in C. Both phases are filtered: the D26 `Pending` replay (`db.pending_payments`) and the
  schedule pass (`db.due_schedules`).
- **R2 (invariant):** At most one run per community at a time, and an all-communities run (D36)
  never overlaps any community run.
- **R3 (precondition):** Every run started by the command takes its community's lock before
  touching any Payment; a run that cannot get it does nothing to that community.
- **R4 (invariant):** With `ENVIRONMENT=production`, the API process and the command refuse to
  start if `DEMO_MODE` is on, so neither `POST /payment-runs` nor a client-chosen `today` can exist
  in production.
- **R5 (postcondition):** A stopped run (D31) in one community leaves its committed Payments as
  they are and does not stop the other communities' runs.

## 7. Edge cases

- Two schedulers fire at once: the second gets `locked` for each community the first holds.
- A demo run is going when the command starts locally: every community prints `locked`.
- A community whose dues are set after the command lists communities: picked up next day.
- A crash mid-community: the next day's run replays that community's `Pending` Payments (D26).
- A run that crosses UTC midnight keeps the date it started with.
- A unit moved between communities: not possible (S-1 §5, `units.community_id` fixed).

## 8. Decisions

- **D1 — Build the D19 command; it replaces the demo endpoint for real runs.** **Required
  (review NFR-4, P0)** in direction; the shape below is **Proposed (review NFR-4 / agent),
  owner: Team.**
- **D2 — Community filter in `run_due_payments(today, community_id=None)`.** `db.due_schedules`
  and `db.pending_payments` gain the same optional argument and add `AND u.community_id = %s`
  (pending replay joins `units`). `None` keeps today's all-communities behaviour, so D36 and the
  existing tests are unchanged. This is the third option of ADR 0006 ("A run scoped to one
  community"; the brief calls it option B — the ADR does not letter its options), which the ADR
  noted "needs changes to `run_due_payments`, `due_schedules` and `pending_payments`, which are
  already mutation-tested". So mutation testing is re-run on those functions and the score must
  not fall below the final-milestone level (review NFR-13). **Proposed (agent), owner: Team.**
- **D3 — Lock scheme.** Same mechanism as S-6 D32 (session advisory try-lock on a connection of
  its own, released in `finally`). A community run takes `pg_try_advisory_lock_shared(RUN_LOCK_KEY)`
  then `pg_try_advisory_lock(COMMUNITY_RUN_LOCK_CLASS, community_id)` (two-int form); the D36 run
  keeps its exclusive `pg_try_advisory_lock(RUN_LOCK_KEY)`. PostgreSQL keeps the one-bigint and
  two-int key spaces apart, so the shared global lock is what stops a demo run and a community run
  overlapping; community runs share it and never block each other. New context manager
  `db.community_run_lock(community_id)`. **Proposed (agent), owner: Team.**
- **D4 — One community at a time, sequentially, in one process.** Simpler than parallel workers;
  NFR-10's "daily run finishes within 1 hour" is measured on it. **Proposed (review NFR-4 / agent),
  owner: Team.**
- **D5 — `ENVIRONMENT`** from `COMMUNITYCONNECT_ENVIRONMENT`: `development` (default) or
  `production`; any other value refuses start-up. **Proposed (agent), owner: Team.**
- **D6 — One start-up check, `settings.check_startup()`**, called next to
  `processor.configure_from_settings()` in `app.main.__getattr__` and at the start of
  `app.run_payments.main`. In production it refuses: `DEMO_MODE` on; `PROCESSOR=fake`. It also
  checks S-16 R3 (lists disjoint). **Proposed (agent), owner: Team.** Refusing `fake` in production
  goes beyond the review's wording; the team may drop it.
- **D7 — Exit codes** as in §4. Exit 2 for config follows S-6 D33; 1 and 3 are new.
  **Proposed (agent), owner: Team.**
- **D8 — Scheduler:** once a day at a fixed UTC time, by the host's scheduler (cron, a systemd
  timer or a platform cron job), with its exit code alerted on (NFR-9). Product and time not chosen.
  **Proposed (review NFR-4), owner: Team.**
- **D9 — Keep `POST /payment-runs` for local demo only**, all communities, as D36. **Proposed
  (agent), owner: Team.**

**Open questions**
- **OQ-1:** Should a community whose lock is `locked` be retried later the same day, or wait for
  tomorrow? Draft: wait (retries and replay are idempotent, D4, D26).
- **OQ-2:** The D26 replay still takes no unit-row lock; per-community locking keeps the
  single-runner assumption true per community but the D35 residual duplicate-charge risk remains.
- **OQ-3:** Should a run write an NFR-5 audit event (`payment_run.completed`)? Not in this draft.

## 9. Tests

All in `tests/test_run_payments.py` (new; outside the lock scope) unless stated. FakeProcessor only.

| ID | Test | Rule |
|---|---|---|
| T-1 | `test_run_for_one_community_never_charges_another`: due debit schedules in A and B; run A; only A's tokens reach the processor; B has no Payment | R1 |
| T-2 | `test_pending_replay_is_scoped_to_the_community`: `Pending` in A and B; run B; A's stays `Pending`, never sent | R1 |
| T-3 | `test_run_without_community_covers_all`: `community_id=None` gives the pre-NFR-4 result | D2 |
| T-4 | `test_community_lock_blocks_same_community_only`: hold A's lock; command prints `community=A locked`, runs B, exits 3 | R2, R3 |
| T-5 | `test_demo_run_and_community_run_exclude_each_other` both ways (`409` for the demo run; `locked` for the command) | R2 |
| T-6 | `test_startup_refuses_demo_mode_in_production`: `ENVIRONMENT=production` + `DEMO_MODE=1`; `app.main.app` raises and the command exits 2 without touching Payments | R4 |
| T-7 | `test_startup_refuses_unknown_environment`; `test_startup_refuses_fake_processor_in_production` | D5, D6 |
| T-8 | `test_command_output_and_exit_zero`; `test_command_exits_2_without_stripe_key` (S-6 D33) | D7 |
| T-9 | `test_stopped_community_does_not_stop_others`: A's run raises the D35 `RuntimeError`; B still runs; exit 1 | R5 |
| T-10 | `test_command_has_no_today_option` | D1 |
| T-11 | Existing D36 tests (`tests/test_run_lock.py`, `tests/api/test_s6_api.py`) pass unchanged | D9 |
| T-12 | Mutation run on `run_due_payments`, `due_schedules`, `pending_payments`, `community_run_lock`; score not lower than the final milestone | D2 |
