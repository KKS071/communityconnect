# Prompt 92 — FINAL-02: Final Milestone Implementation Plan and Design Amendments FA-1 to FA-4

## Objective

Plan the implementation of the CS 690 Final Project Milestone for CommunityConnect. Then, as Phase 0
step 5 of the approved plan, draft the design-doc amendments (FA-1 to FA-4) to S-1 and S-6 that
must be merged before any contract, test or code change (handout 4e).

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent, in plan mode for the
  planning part.
- Subagent: the built-in Claude Code `Plan` agent (read-only), which designed the phased plan.
- Human: Gustavo Abreu, in a single Claude Code session.
- Outputs:
  - The approved plan, saved outside the repository at
    `~/.claude/plans/let-s-go-ahead-and-foamy-hamster-of-e4ae94c2-a3ba-4580-a3bf-51ca5be9796b.md`.
    It is not the handout's `docs/plans/backend-plan.md`, which comes later (4c).
  - `agent-patches/AGENT-26-FINAL-design-amendments-FA1-FA4.patch` (changes `docs/design/S-1.md`
    and `docs/design/S-6.md`).

## 1. Human prompt (verbatim)

> Let's go ahead and create the neccessary implementation plan to meet our objectives

## 2. Human decisions in the session (answers to the agent's questions, verbatim)

| Gate | Question | Answer |
|---|---|---|
| G-1 | How should the new page be built and served? (S-6 D10 must be amended by the team either way.) | JS framework (React/Vite) |
| G-2 | AC-19 to AC-22 rely on the payment run and on manual payments, which have no endpoints. How should they be exercised? | Add API endpoints |
| G-4 | Should the spec layer (2c) move request validation to typed Pydantic models? | Pydantic, same messages |
| G-6 | What timeline should the plan target? | do not worry about timeline for now |

The human then approved the plan when the agent presented it (plan-mode exit). The agent drafted
AGENT-26 on its own initiative after that approval, as Phase 0 step 5 of the plan. There was no
separate prompt for it. Later human message, verbatim:

> draft the ledger entry and prompt for AGENT-26

## 3. Subagent prompt: built-in `Plan` agent (verbatim)

```text
Design a detailed, phased implementation plan for the CS 690 Final Project Milestone for the CommunityConnect repo at /Users/gustavoabreu/njit/cs690/communityconnect (read-only; do not modify anything). Return the plan as text.

## Sources to read
- Handout text: /private/tmp/claude-501/s/974257416938/scratchpad/final-handout.txt (Deliverables 1–12, turn-in table, AI policy).
- Expectations artifact (already drafted, staged on branch docs/final-milestone-expectations): /Users/gustavoabreu/njit/cs690/communityconnect/.agentic-sdlc/artifacts/01-requirements.md — FM-* expectations, SEQ-1..SEQ-11 ordering rules, AMB-1..16, gates G-1..G-6.
- CLAUDE.md, AGENTS.md, .claude/settings.json, .claude/agents/*.md (subagent format), README.md.
- docs/design/S-1.md and docs/design/S-6.md (§4 Interface, §5 Data, §6 Rules, §8 Decisions incl. D10 "no user interface is built", D20, D27, OQ1–OQ5), docs/requirements/backlog.md, docs/requirements/traceability.md.
- app/main.py, app/access.py, app/auth.py, app/db.py, app/payments.py, app/processor.py, app/clock.py, app/seed.py, app/settings.py; tests/conftest.py (World fixture, per-test schema), tests/helpers.py, tests/test_s1_requests.py, tests/test_s6_payments.py, tests/test_s6_properties.py, tests/acceptance/*; pyproject.toml (mutmut), pytest.ini, requirements.txt, docker-compose.yml, scripts/.

## Facts already established
- Stack: Python 3.12 venv, FastAPI, psycopg 3, PostgreSQL 16 via docker compose (data persists in pgdata volume). 202 tests pass; 94.34% combined coverage; coverage gate only on command line. No Pydantic models: main.py hand-validates (`_json_object`, isinstance checks) with exact 422 messages asserted by unlocked tests (tests/test_s1_requests.py:263, tests/test_s6_payments.py:423-452). tests/test_s1_requests.py:215 test_d6_membership_checked_before_body requires 404-before-422 ordering. Error shape is {"detail": "<message>"}; hidden records return 404 {"detail":"Not found"} (S-1 R2).
- run_due_payments(today) and record_manual_payment(unit_id, billing_month) are Python functions only; processor default is StripeTestProcessor (always ProcessorUnavailable); FakeProcessor exists with declined_tokens; clock.now() is the UTC clock; processor.set_processor() swaps the processor in-process.
- requirements.txt uses >= (unpinned). No .env.example. No demo-data loader (seeding must use app/seed.py functions per S-1 D13/D17). No CORS, no static serving. Node v20.17 is installed (nvm) on the lead's Intel Mac; Node 20's built-in test runner lacks coverage-threshold flags. Fresh install on Intel Mac needed Rust for libcst (mutmut dep); system PostgreSQL 18 can hold port 5432.
- Team: Gustavo Abreu (project lead), Kundan Singh (requirements + quality/test lead), Sandeep Garg (architecture lead). Branch convention `<type>/<desc>`, merged via GitHub PRs; commit style `docs(m2): ...`; AGENTS.md wants `task n: <desc> (AC/INV IDs)` for build tasks; one task per commit, one ledger entry per task, prompts saved in prompts/ (next number 91 is in use by the staged FINAL-01 work, so next is 92).
- Governance constraints the plan MUST respect: agent works patch-only into agent-patches/ unless the team changes CLAUDE.md; agent never edits AGENTS.md, CLAUDE.md, .claude/, README.md, requirements.txt, pytest.ini, docs/, LEDGER.md, prompts/, evidence/, tests/acceptance/, tests/conftest.py — those are human edits or human-applied patches; agent never pushes/merges/tags (humans do); evidence files must be raw tool output; postmortem, contribution statements, Q&A are humans' own words. Every change lands on a feature branch; humans merge via PR.

## Team decisions just made (gates)
- G-1 page: **React + Vite** single-page app (new npm dependencies: react, react-dom, vite, @vitejs/plugin-react, and a test/coverage stack such as vitest + @vitest/coverage-v8 + jsdom/@testing-library — propose the minimal set). Needs package-lock.json, Node prerequisite (pick a version policy), README Run it updates. S-6 D10 must be amended first by the team. The page needs a user selector for X-User-Id (no login; S-1 D1). Decide dev serving (Vite dev server proxy vs CORS) and how "start the whole system with one command" works, and whether FastAPI serves the built bundle.
- G-2: **Add API endpoints** for the payment run and manual payment. Plan must propose (as design-doc changes for team approval, design-doc-first per handout 4e): endpoint paths, who is authorized (manager of the community? admin?), how `today` is supplied safely (e.g., only when a demo/test setting allows; otherwise server date), how the processor is selected at runtime (setting e.g. COMMUNITYCONNECT_PROCESSOR=fake|stripe_test, fake declined tokens), status codes/messages, and how this interacts with OQ5 (manual payment refused while Pending), D27 errors AlreadyPaid/PaymentPending, and the 404 rule.
- G-4: **Pydantic, same messages**: strict request models + response models, a RequestValidationError handler mapping shape errors to 422 "Invalid request body", value rules keeping exact messages; membership check must stay before body validation (make it a dependency) to keep test_d6_membership_checked_before_body passing; no test expected value changes.
- G-6: no timeline pressure; plan everything fully and in the handout's required order.
- Still open (put as explicit human decision steps in Phase 0): G-3 what "red" means for existing endpoints; G-5 agent authorization (update CLAUDE.md source of truth to the final handout, allow-list for running `pytest tests/api`, uvicorn, npm test, mutmut; whether patch-only stays). Also the uncommitted .claude/settings.json local change.

## What I need from you
A phased plan that follows the handout's required order (design before code; tests/api + api-red + deny rule + tag final-tests-locked before plan/build; backend-plan.md before first build commit; characterization tests before module changes; design-doc → test → code for changes; green + lock-diff check; fresh clone; v1.0). For each phase give: goal, feature branch name, ordered tasks (each with FM/AC/INV IDs it satisfies, files to create/change, who does it: agent-via-patch / test-writer / reviewer / contract-checker / human-only), the check that ends the task, evidence file produced, and ledger/prompt obligations. Specifically cover:
1. Phase 0 governance (CLAUDE.md/AGENTS.md/settings updates by humans, S-6 D10 amendment, G-2 design-doc changes, G-3/G-5 decisions), and committing the FINAL-01 expectations branch.
2. Backend design docs: docs/backend-design.md (tables from db.py with types/required/unique; INV-1..n derived from S-1 R1–R5, S-6 R1–R5 and schema constraints with enforcement points; API contract table incl. the new payment-run and manual-payment endpoints and any page needs; one error shape), docs/architecture.md + diagram (suggest a text-based diagram source that renders to an image, e.g. Mermaid/PlantUML → PNG/SVG, noting tool needs), ADRs (propose 4–5 concrete ADR titles: e.g. PostgreSQL without ORM, 404 for hidden records, claim-before-charge idempotency, React/Vite page + serving, payment run exposed via API with demo-date guard).
3. contract-checker subagent file content outline (match .claude/agents format; read-only tools).
4. tests/api design: file layout (e.g., tests/api/test_s1_api.py, test_s6_api.py, test_errors_api.py), reuse World fixture, one test per AC (AC-1..6, AC-18..22) named with AC IDs, one per contract error status code, how AC-19..22 call the new endpoints with fake processor/date, what will be red (new endpoints, typed-model behaviours) vs green, and the lock.
5. Build tasks (bounded, numbered, each `task n: ... (IDs)`): Pydantic models + handler + dependency-based membership; processor/clock selection settings; payment-run endpoint; manual-payment endpoint; static/bundle serving or CORS; demo-data loader script (scripts/load_demo_data.py using app/seed.py + API); one-command start (Makefile targets: install, run, test, demo-data) incl. docker compose; .env.example; pinned requirements (and consider splitting dev tools like mutmut into requirements-dev.txt — flag as a team decision given the Rust/libcst issue).
6. Frontend: React/Vite app layout (e.g. web/src/api/data.js as the single data module; components for S-1 requests list/submit/detail incl. "Not found" state, S-6 schedule create/show, payments-by-month, manager actions: run payments (demo), record manual payment), the AMB-1 resolution compatible with 5a "pin it first" (e.g. first ship the page with an in-memory/localStorage data module, characterize it with vitest in tests/characterization/ or web/tests/characterization — note handout path tests/characterization/ and how a JS test there is run), then swap to API keeping function names (async change → callers + characterization tests in same commit), characterization-after run, contract-checker run, screenshots after restart, README Try the story.
7. Test strength: coverage gates committed for backend (resolve AMB-7 side effects with mutmut) and frontend (vitest thresholds in vite config), property-based test over random API request sequences checking one INV (Hypothesis + TestClient on fresh schema), full mutation run on backend logic modules with committed config and survivor triage, traceability matrix update.
8. Fresh-clone check by a non-README-author, release tagging, ledger completion audit (80 entries vs 124 commits, missing model versions, broken prompt paths), FINAL.md assembly in required order, report and slides (human-written parts flagged), backup video.
9. Risks and the verification approach end-to-end (commands to run: docker compose, uvicorn/one command, npm test with coverage, pytest with coverage, mutmut, git diff lock check).
Be concrete about file paths and reuse existing functions (name them with paths). Flag any place where the plan would contradict CLAUDE.md/AGENTS.md or a design doc, and any decision that still belongs to the team.
```

## 4. Result summary

**Plan.** The plan covers ten phases (0 to 9) on separate feature branches, in the handout's
required order. The Plan agent reported eleven findings. The main agent checked the two it
depended on most:
- FastAPI reads the request body before it runs dependencies (`fastapi/routing.py:472` vs
  `:529`, FastAPI 0.165.2), so a plain Pydantic body parameter would break S-1 D6 and D15.
- The uncommitted `.claude/settings.json` change also removes the `git push` deny rules.

Both were confirmed.

**AGENT-26 (FA-1 to FA-4)** amends S-1 §2, §3, D7, D13, D17 and D21, and S-6 §2, §4, D10, D12,
D13, D19, D27, D28 and D32. It adds D36 (`POST /payment-runs`), D37 (manual-payment endpoint) and
D38 (runtime settings), and updates two known-limitations items.

**Choices still for the team to confirm:**
- run authorization (any manager, demo mode only)
- `today` accepted only in demo mode
- `409` when dues are not set
- the wording of the new error messages

`git apply --check` passed. Nothing was applied, committed or pushed by the agent.
