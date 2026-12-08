# Prompt 150 — T3 S-19 backend tests before implementation

Date: 2026-12-08. Tool: OpenAI Codex. Human: Gustavo Abreu.

## Human prompt (verbatim)

> Approved. Go ahead with all seven T3 steps, including the age groups, demo admin provisioning, dependency pins, and OpenAPI test changes. Run the checks and commit each step.

## Approved step

Add tests/test_estate_summary.py and tests/test_estate_demo.py from docs/contract/criteria; add GET /admin/estate-summary and six model names to tests/test_export_openapi.py. Run focused tests before code and record actual results; commit tests separately. The test-writer corrected its snapshot query before execution to use users(id) and memberships(user_id,community_id) ordering; no expected value was changed.

Prepare a unique patch, check and apply it, review the diff, run the named checks and commit
this step separately. Preserve locked tests, existing test expected values except the
explicitly approved OpenAPI contract additions, and unrelated local edits. Never push.
