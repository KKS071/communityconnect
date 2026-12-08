# Prompt 151 — T3 S-19 backend implementation and demo admin

Date: 2026-12-08. Tool: OpenAI Codex. Human: Gustavo Abreu.

## Human prompt (verbatim)

> Approved. Go ahead with all seven T3 steps, including the age groups, demo admin provisioning, dependency pins, and OpenAPI test changes. Run the checks and commit each step.

Subsequent user authorization (verbatim):

> let's make sure we push this code

## Approved step

Implement the approved aggregate-only estate endpoint, auth helper, named age setting, typed models and OpenAPI publication; add opt-in seed.provision_demo_admin and CLI, preserving the eight-user loader. Run focused and full backend checks, review scope/security and commit separately before page commits.

Prepare a unique patch, check and apply it, review the diff, run the named checks and commit
this step separately. Preserve locked tests, existing test expected values except the
explicitly approved OpenAPI contract additions, and unrelated local edits. Push the completed branch only after all seven steps/checks, under the subsequent explicit user authorization; do not force-push or merge.
