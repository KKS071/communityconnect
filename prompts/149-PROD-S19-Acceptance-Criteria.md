# Prompt 149 — T3 S-19 acceptance criteria and traceability

Date: 2026-12-08. Tool: OpenAI Codex. Human: Gustavo Abreu.

## Human prompt (verbatim)

> Approved. Go ahead with all seven T3 steps, including the age groups, demo admin provisioning, dependency pins, and OpenAPI test changes. Run the checks and commit each step.

## Approved step

Add AC-60..66 in Given/When/Then form and traceability for scoped auth, counts, age boundaries, Paid months, live safe snapshots, accessible single dashboard and opt-in demo provisioning. Commit criteria before tests and code.

Prepare a unique patch, check and apply it, review the diff, run the named checks and commit
this step separately. Preserve locked tests, existing test expected values except the
explicitly approved OpenAPI contract additions, and unrelated local edits. Never push.
