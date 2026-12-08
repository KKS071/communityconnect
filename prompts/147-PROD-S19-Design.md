# Prompt 147 — T3 S-19 design and optional demo workflow

Date: 2026-12-08. Tool: OpenAI Codex. Human: Gustavo Abreu.

## Human prompt (verbatim)

> Approved. Go ahead with all seven T3 steps, including the age groups, demo admin provisioning, dependency pins, and OpenAPI test changes. Run the checks and commit each step.

## Approved step

Create docs/design/S-19.md with exact response fields, metric/age/month semantics, scoped admin access, live snapshots, accessible page behavior and opt-in demo admin; append setup to docs/sample-data.md. Commit design before API contract, criteria, tests or code.

Prepare a unique patch, check and apply it, review the diff, run the named checks and commit
this step separately. Preserve locked tests, existing test expected values except the
explicitly approved OpenAPI contract additions, and unrelated local edits. Never push.
