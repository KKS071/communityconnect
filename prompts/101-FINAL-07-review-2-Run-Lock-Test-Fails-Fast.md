# Prompt 101 — FINAL-07 Review Change 2: Run-Lock Test Fails Fast, for the Right Reason (Deliverable 4b)

## Objective

Handout 4b requires that each API test fail because the endpoint is missing, not because of a
mistake in the test.

**Problem:** the run-lock tests behaved badly when the route was missing.
- The tests are `test_payment_runs_409_run_already_in_progress_api` and
  `test_inv15_one_api_run_at_a_time_and_lock_released_api`, through the helper `run_in_progress`.
- With no `POST /payment-runs` route, they waited 10 s and then failed with a vague message.
- `test_inv15` could also hide an exception in the first run behind a `KeyError`.

**Goal:** make them fail at once, naming the response they got. The success path stays unchanged.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the `test-writer` subagent wrote the patch;
  - the main agent reviewed it and applied it on the human's instruction.
- Human: Gustavo Abreu.
- Output: `agent-patches/AGENT-41-FINAL-review-run-lock-test-fails-fast.patch`, applied and
  committed on its own, after review change 1 (AGENT-40, `11372b9`).

## 1. Human prompts (verbatim)

> prepare Kundan's review changes as patches

> apply AGENT-41 and commit

## 2. Brief given to test-writer (summary)

- If the first run ends before it reaches the processor, fail at once with its status and body.
- Always release and join the worker thread.
- Do not let a hung run leak past the test unnoticed.
- No new expected values; the patch changes only failure messages and timing (S-6 D32, D36
  step 4 were already cited).

## 3. Main-agent review

- **Patch check:** `git apply --check` passed on top of `11372b9`. The subagent had also checked
  that AGENT-40 and AGENT-41 apply in either order with identical results.
- **Success path:** unchanged. The helper still yields once `gate.entered` is set, and
  `result["resp"]` holds the first response.
- **New `test_inv15` assertion:** `"error" not in first` only reports an exception instead of a
  `KeyError`. It adds no expected value.
- **Limitation stated by the subagent:** Python cannot kill a thread. A run that hangs somewhere
  other than the gate fails the test after the join timeout, but its daemon thread may outlive
  the test.
