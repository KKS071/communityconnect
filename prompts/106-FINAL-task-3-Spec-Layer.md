# Prompt 106 — Backend Plan Task 3: Spec Layer for the Existing Routes (AC-1, AC-2, AC-18; INV-3, INV-5)

## Objective (handout 4d bounded-task prompt)

> Implement the spec layer (§3, §5, §7) for the six existing routes from
> docs/backend-design.md. Change only `app/main.py`. Do not change `app/models.py`, any other
> `app/` file, any test, `docs/` or `pytest.ini`. Show me a plan and wait. Stop when the OpenAPI
> tests for existing routes in `tests/api/test_spec_layer_api.py` pass and the full
> `python -m pytest` has no new failures.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent. No subagent.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-51` (`app/main.py`);
  - `AGENT-52` (this prompt and Entry 96).

## 1. Human prompts (verbatim)

> continue with Phase 5, task 3

> approved, go ahead with task 3

> commit task 3 when the suite finishes

## 2. How the agent did it

1. **Plan.** The agent showed the plan and the 9 cases it expected to turn green, then waited
   for approval.
2. **Dependencies.**
   - `community_resident(community_id, user=Depends(current_user))`: FastAPI resolves the
     sub-dependency first, so 401 comes before the path id check.
   - `json_body` depends on the access dependency. FastAPI's per-request cache runs the
     membership check once.
3. **OpenAPI.** Each POST has an explicit `requestBody` `$ref`, and an `app.openapi` override
   adds all eight model schemas.
4. **Runs:**
   - S-1 tests;
   - the spec-layer subset;
   - then the full suite, in the background.
5. **Comparison.** The failing test names were compared with `api-red.txt` before committing.
