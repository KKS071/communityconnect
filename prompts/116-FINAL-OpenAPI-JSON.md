# Prompt 116 — `docs/openapi.json` Exported (handout 2b)

## Objective

Export the API's OpenAPI document with the task 12 script and commit it as `docs/openapi.json`.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Human: Gustavo Abreu.
- Output: `docs/openapi.json`, plus `AGENT-82` (this prompt and Entry 106).

## 1. Human prompt (verbatim)

> commit docs/openapi.json when the export is done

## 2. How the agent did it

1. **Export.** Ran `python scripts/export_openapi.py`, then `--check` (exit 0).
2. **Compared with the contract.** Listed the paths, methods and component schemas against
   `docs/backend-design.md` §4 and §7.
3. **Recorded the gap.** Noted that FastAPI's default 422 schemas are published even though the
   API's 422 body is `{"detail": ...}`.
