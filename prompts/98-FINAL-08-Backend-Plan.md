# Prompt 98 — FINAL-08: Backend Plan in Plan Mode (Deliverable 4c)

## Objective

Plan the backend build before any build edit (handout 4c). The plan has:
- a How section: files, data shapes, schema, and how the page will call the API;
- numbered tasks, each naming the AC or INV IDs it makes pass.

The plan is saved as `docs/plans/backend-plan.md`.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent, in **plan mode**
  (`EnterPlanMode` / `ExitPlanMode`). No subagent ran.
- Human: Gustavo Abreu, who approved the plan in plan mode.
- Output: `agent-patches/AGENT-37-FINAL-backend-plan.patch` (the plan, this prompt and Entry 88),
  applied by the agent and committed on its own, as one feature.

## 1. Human prompt (verbatim)

> continue with Phase 4, the backend plan

## 2. How the agent did it

- **Plan mode, read-only.** Before planning, the agent read:
  - `app/main.py`, `access.py`, `auth.py`, `settings.py`, `processor.py`;
  - the function lists of `db.py`, `payments.py` and `seed.py`;
  - S-6 D36 to D38 and S-1 FA-1 to FA-4;
  - the OpenAPI expectations in `tests/api/test_spec_layer_api.py`;
  - the tests that depend on `ValueError` from manual payments.
- **Approval.** The plan was written to the plan-mode file and approved through `ExitPlanMode`.
- **Four changes found while planning** (listed in the plan for the team to confirm in FINAL.md):
  1. `DuesNotConfigured` is raised in `payments.py`, from a `"NoDues"` result returned by `db.py`,
     because `payments.py` already imports `db.py` and raising it in `db.py` would be a circular
     import.
  2. `POST /payment-runs` is a sync route.
  3. `today` must match `YYYY-MM-DD` exactly.
  4. The run route is registered from DEMO_MODE when the app is created.
- **Coverage check after approval.** The check in the plan's own Verification section found that
  AC-3 to AC-5, INV-1 and INV-6 had no task row. They already hold, so the agent added an
  "Already met" line naming the tests that guard them. It made no other change to the approved
  text, apart from replacing the plan-mode notes with a status line and an "After this plan"
  section.
