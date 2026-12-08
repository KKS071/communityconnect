# ADR 0004: Typed request models, validated inside a dependency after the 401 and 404 checks

**Status:** accepted (final milestone; S-1 D7 and S-6 D12, amended by FA-3).

## Context

The handout (2c) asks for typed models that reject bad input before the logic runs. Today
`app/main.py` validates bodies by hand, with exact 422 messages that tests assert
(`tests/test_s1_requests.py:263`, `tests/test_s6_payments.py:423-452`).

The check order is a privacy rule (ADR 0002): a non-member must get 404 before any body error
(S-1 D6; `tests/test_s1_requests.py:215`). FastAPI parses a declared body parameter before it runs
dependencies (`fastapi/routing.py:472` vs `:529`, FastAPI 0.165.2), and it checks Content-Type by
default, while S-1 D15 says Content-Type is not checked.

## Options

| Option | DI | PI | R | Notes |
|---|---|---|---|---|
| Keep hand validation in `main.py` | + rules enforced | + order kept | − no typed contract in OpenAPI | Weak against handout 2c |
| Pydantic models as plain FastAPI body parameters | + typed | − bad JSON from a non-member gets 422 before 404, which leaks existence | − breaks D6, D15 and an existing test | Simplest code, wrong order |
| **Pydantic models validated inside a dependency that depends on the membership dependency** | + typed, exact messages | + 401, then 404, then 422 order guaranteed | + models published to OpenAPI via `openapi_extra` | A little more code |

## Decision

Request and response bodies use Pydantic models in `app/models.py`. Validation runs in a
dependency (`json_body(Model)`) that depends on the caller and membership dependencies, using
`Model.model_validate_json(await request.body())`.
- Shape and type errors become `422 "Invalid request body"`.
- Value rules raise the existing exact messages, in field order.
- Responses use response models, so `ScheduleOut` has no `token` field (INV-8).
- No test's expected value changes.

**Decided by:** Sandeep Garg (architecture lead), as stated by Gustavo Abreu on 2026-12-07. The
gate choice G-4 ("Pydantic, same messages") was entered by Gustavo Abreu in the Claude Code
session that day.

## Consequences

- **Easier:**
  - The contract is machine-checkable and visible in `docs/openapi.json`.
  - The token can never leak through a response by accident.
- **Harder, and the later cost:**
  - The pattern is unusual for FastAPI, so new contributors (and the agent) might "simplify" it
    back to body parameters. `tests/api/test_spec_layer_api.py` must guard the 404-before-422
    order and the Content-Type rule.
  - OpenAPI request schemas must be attached by hand (`openapi_extra`).
