# Prompt 152 — T3 S-19 page tests before implementation

Date: 2026-12-08. Tool: OpenAI Codex. Human: Gustavo Abreu.

## Human prompt (verbatim)

> Approved. Go ahead with all seven T3 steps, including the age groups, demo admin provisioning, dependency pins, and OpenAPI test changes. Run the checks and commit each step.

Subsequent user authorization (verbatim):

> let's make sure we push this code

## Approved step

Add web/src/panels/estate.test.jsx, additive data.test.js API cases and test-only fakeApi estate route. Test one admin dashboard, non-admin gating, scoped tables/charts, API-bound age labels, empty/error/Retry/Refresh states and stale response suppression. Fake month-axis helper corrections preserve all expected values. Commit tests before page implementation.

Prepare a unique patch, check and apply it, review the diff, run the named checks and commit
this step separately. Preserve locked tests, existing test expected values except the
explicitly approved OpenAPI contract additions, and unrelated local edits. Push the completed branch only after all seven steps/checks, under the subsequent explicit user authorization; do not force-push or merge.
