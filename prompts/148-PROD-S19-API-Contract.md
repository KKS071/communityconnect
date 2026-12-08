# Prompt 148 — T3 S-19 API contract and invariants

Date: 2026-12-08. Tool: OpenAI Codex. Human: Gustavo Abreu.

## Human prompt (verbatim)

> Approved. Go ahead with all seven T3 steps, including the age groups, demo admin provisioning, dependency pins, and OpenAPI test changes. Run the checks and commit each step.

## Approved step

Amend backend design §2/§4/§5/§6/§7 with GET /admin/estate-summary, exact nested EstateSummaryOut models, INV-77..83, check/snapshot order, named age display setting, and OpenAPI publication requirements. Commit before criteria/tests/code.

Prepare a unique patch, check and apply it, review the diff, run the named checks and commit
this step separately. Preserve locked tests, existing test expected values except the
explicitly approved OpenAPI contract additions, and unrelated local edits. Never push.
