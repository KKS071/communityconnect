# Prompt 123 — Mutation Run on the Backend (Deliverable 6c)

## Objective

Handout 6c:
1. Run mutation testing on the backend.
2. Report the score as killed ÷ tested.
3. Triage up to 10 survivors.

## Execution

- Date: 2026-12-08, 06:18 to 06:45 UTC.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Command: mutmut 3.10.0 (`requirements-mutation.txt`).
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-91` (`pyproject.toml` `[tool.mutmut]`);
  - `AGENT-100` (this prompt and Entry 113);
  - `evidence/final/mutation-backend.txt`.

## 1. Human prompts (verbatim)

> Is there a way to parallelize the work

> yes, set up the mutation run

## 2. How the agent did it

1. **Scope.** The full suite takes about 15 minutes, too slow to run once per mutant.
   - Mutated: `app/payments.py`, `app/access.py` and `app/models.py`.
   - Tests run: `tests/test_models.py`, `tests/test_access.py`,
     `tests/test_manual_payment_errors.py`, `tests/test_s6_payments.py` and `tests/acceptance`.
   - The reason each other module is left out is written in `pyproject.toml`.
2. **Its own database.** The agent created a separate test database, `communityconnect_test_mut`,
   in the Docker PostgreSQL, so the run never clashed with other test runs.
3. **Result.**

   | Measure | Value |
   |---|---|
   | Mutants | 384 |
   | Killed | 334 |
   | Timed out | 27 |
   | Survived | 23 |
   | No tests | 0 |
   | Score, killed ÷ tested | 334 / 384 = **87.0%** |
   | Detected ((killed + timeout) ÷ tested) | 361 / 384 = **94.0%** |

   The mutated code was the code at `c92c135`; the run started before the contract-check fixes
   were applied.

## 3. Survivor triage (10 of 23; the agent's reading, for the team to confirm in FINAL.md 6c)

| # | Mutant | Change | Verdict | Why / what would kill it |
|---|---|---|---|---|
| 1 | `x_run_due_payments__mutmut_24`, `_71`, `_115`, `_155` (4) | `continue` → `break` in the replay and schedule loops | **Test gap** | Every test that reaches these lines has one Pending payment or one due unit per run; a run with two units where the first is skipped would kill them |
| 2 | `x_run_due_payments__mutmut_84`, `_150`; `x__count_outcome__mutmut_14` (3) | `counts[...] += 1` → `= 1` | **Test gap** | No test counts 2 or more in one bucket in one run; a run with two Paid months (or two declines) would kill them |
| 3 | `x_run_due_payments__mutmut_28`, `_29`, `_30`, `_77` (4) | the ACH skip in the D26 replay: `"ach"` changed, or `continue` → `break` | **Test gap** | No test replays a Pending payment whose method is `ach` (D34 says ACH is never charged automatically, so a Pending ACH payment can only be made by hand) |
| 4 | `x__charge_pending__mutmut_28` | `processor_id` saved as `None` | **Test gap** | No test reads the stored `processor_id` (D20: it is stored when the payment becomes Paid or Failed); PaymentOut does not return it |
| 5 | `x_run_due_payments__mutmut_109` | `attempt < MAX_PAYMENT_ATTEMPTS` → `<=` | **Probably equivalent** | `db.claim_pending_payment` re-checks the attempt limit under the unit lock (Entry 54, D35), so the extra attempt is refused there; to be confirmed |
| 6 | `x_run_due_payments__mutmut_100` | the retry condition changed | **Check** | Same area as row 5; the team should read the diff (`mutmut show app.payments.x_run_due_payments__mutmut_100`) |
| 7 | `x__charge_pending__mutmut_38`, `_39`, `_40` (3) | the `"Unchanged"` return value renamed | **Equivalent** | The caller only distinguishes Paid and Failed; any other string is counted the same way, so the value is never compared |
| 8 | `x__timestamp__mutmut_2`, `_3`, `_4` (3) | the `created_at` format string changed | **Test gap** | No test of `payments.py` compares a payment's `created_at` with the clock; the API tests check it (`tests/api`) but are not in the mutation selection |
| 9 | `x__charge_pending__mutmut_13` | the `ValueError` message becomes `None` | **Equivalent for behaviour** | Tests check that the run stops (D31), not the message text |
| 10 | `x_require_member__mutmut_7` | SQL keywords in lower case | **Equivalent** | SQL keywords are case-insensitive |
