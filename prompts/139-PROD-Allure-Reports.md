# Prompt 139 — Allure Test Reports for the Backend and the Page

## Objective

One Allure report for every test: the backend (pytest) and the page (Vitest), grouped by test
layer, story and acceptance criterion, built by one command.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Human: Gustavo Abreu.
- Outputs: `AGENT-127` (the Allure files, this prompt and Entry 129).

## 1. Human prompt (verbatim)

> We will want to have Allure for the tests reports and the documentation should be equiped with mermaid/c4 diagrams explaining the whole application, boundaries, constraints, technical architecture and deployment artifacts.  The read me should be as simple to follow as possible to make sure that a cold reader can actually bring up the environment. I alsso want you to put the prerequisites and everything needed to help ensure the person can bring this up and follow the same instrctions to validate if they are setup or setup

Answer to the agent's question on dependencies: "Allure 3, Node only (Recommended)": allure-pytest,
allure-vitest and the Allure 3 CLI; no Java.

## 2. What was done

1. Dependencies (approved): `allure-pytest==2.16.2` (in `requirements.txt`, test section);
   `allure-vitest@3.16.0` and `allure@3.33.0` (exact, npm devDependencies).
2. `tests/allure_labels.py`: a pytest plugin, loaded only by `make report`, that labels each test
   with its feature (story), its AC IDs (story label) and INV IDs (tags) from the test's name. It
   adds labels only.
3. `vite.config.js`: with `ALLURE=1`, Vitest adds the Allure reporter. Normal runs are unchanged.
4. `allurerc.mjs`: the Allure 3 report settings.
5. `Makefile`: `make report` (all tests, then `allure-report/`), `make report-open`.
6. `.gitignore`: `allure-results/`, `allure-report/`.

The diagrams and the README in the same request are separate tasks (see
`docs/plans/production-v1-handover.md`).
