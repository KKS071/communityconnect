# Prompt 153 — T3 S-19 admin estate page

Date: 2026-12-08. Tool: OpenAI Codex. Human: Gustavo Abreu.

## Human prompt (verbatim)

> Approved. Go ahead with all seven T3 steps, including the age groups, demo admin provisioning, dependency pins, and OpenAPI test changes. Run the checks and commit each step.

Subsequent user authorization (verbatim):

> let's make sure we push this code

## Approved step

Implement the one-per-admin EstatePanel, totals/community/status/age/month tables and lazy-loaded Recharts charts, shared getEstateSummary API call and safe async refresh/user-switch behavior. Add optional demo admin separately, preserving the original USERS8 export and untouched selector assertion. Pin recharts3.11.3/react-is19.3.1, add approved /admin dev proxy and existing-token responsive styles. Run page coverage/build, OpenAPI check and real admin/non-admin browser/HTTP checks before commit.

Additional human replies (verbatim):

> Approve the Vite proxy change

> Keep the current selector assertion

The implementation honors the latter by retaining all eight base USERS entries and every existing demo.test.js assertion. ADMIN is a distinct optional option, with matching memberships; no test-only branch or expectation change.


Prepare a unique patch, check and apply it, review the diff, run the named checks and commit
this step separately. Preserve locked tests, existing test expected values except the
explicitly approved OpenAPI contract additions, and unrelated local edits. Push the completed branch only after all seven steps/checks, under the subsequent explicit user authorization; do not force-push or merge.
