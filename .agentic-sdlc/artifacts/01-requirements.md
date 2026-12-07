# 01 Requirements: Final Project Milestone expectations (CommunityConnect)

| Field | Value |
|---|---|
| Stage | AISE Stage 1, Requirements (`agentic-sdlc:requirements` 0.3.4) |
| Subject | CS 690 Final Project Milestone, applied to this repository (stories S-1 and S-6) |
| Status | **DRAFT, agent-prepared, not yet reviewed by a team member** |
| Prepared | 2026-12-07 by Claude Code (Opus 5.5), from the sources in section 2 |
| Repository baseline | `main` at `ecd4b82` (124 commits; tags `m2-tests-locked`, `m2-green`, `m2-submit`). The working tree also has one **uncommitted** change: `.claude/settings.json` no longer has `"disableAutoMode": "disable"`. The permission rules are a turn-in item, so the team decides whether to keep it |
| Due | Canvas: Tuesday 2026-12-08, 5 pm (available until the same time) |
| Review | Independent read-only review by `agentic-sdlc:review-agent` on 2026-12-07: 23 findings, all checked and incorporated (§11) |
| Readiness | **BLOCKED** for the contract, API tests and page work until decision gate G-1 to G-6 (§10) is answered. Documentation-only P0 items can start now |

This file states what must be true at `v1.0` for the final milestone. It does not choose designs.
Where the handout leaves a choice to the team, it is recorded as an option, an assumption or an
open question. Nothing here changes the design docs, the backlog or the tests; humans change those.

## 1. Intent and scope

**Intent (from the handout's learning goals).** At `v1.0` CommunityConnect has a backend designed
before it was coded (data model with invariants, API contract, ADRs). A page drives both
design-doc stories through the API to a database whose data survives a restart. The system runs
from a fresh clone, and the tests' strength is measured. The project is presented as a
professional team would present it, and the provenance ledger accounts for every AI-assisted change.

**In scope.** S-1 (AC-1 to AC-6) and S-6 (AC-18 to AC-22), deliverables 1 to 12 of the handout,
and the turn-in rules.

**Team decision recorded for this draft (2026-12-07, Gustavo Abreu, in a Claude Code session).**
CommunityConnect has been API-only (README.md: "a browser-based payment UI is not delivered"). The
handout assumes a page from Milestones 1 and 2. The team will **build a minimal page** for S-1 and
S-6 in this milestone, so Deliverable 5 applies. See AMB-1 for what that leaves unresolved.
**This decision conflicts with the design doc.** S-6 D10 says "no user interface is built"
(`docs/design/S-6.md:62`). The design doc is the source of truth (AGENTS.md rule 5), and the
handout's 4e requires the design doc to change first. A human must amend S-6 D10, and S-1 if
needed, before any page work (AMB-14, gate G-1).

**Out of scope / non-goals.**
- Optional work (static analysis, security review, AI code review, CI/CD, deployment). It is not
  graded; if done, it is shown in talk part 8 and the report's Optional work section.
- Extra stories. The handout allows stories above the cut line: S-2, S-3, S-4, S-5, S-7, S-10 and
  S-11 (`docs/requirements/backlog.md:137-150`). They are out of scope **by team decision**,
  because extra stories "do not make up for missing required work". S-8 and S-9 are below the cut
  line and not allowed.
- Real payment processing, live Stripe, ACH settlement (CLAUDE.md; S-6 §8 OQ2).
- Real authentication. Identity stays the `X-User-Id` header (S-1 D1, D14).

## 2. Sources and stakeholders

### Elicitation evidence register

| ID | Source | Kind | Used for |
|---|---|---|---|
| SRC-1 | `CS690_Final_Milestone_Handout.docx` (instructor) | Document, authoritative. **Incomplete:** it refers to "a suggested schedule … at the end" and "The Optional Work section at the end", but neither section is in the .docx (AMB-16) | Every FM requirement |
| SRC-2 | Canvas assignment page "Final Project Milestone" | Document | Due date, submission type |
| SRC-3 | Repository at `ecd4b82` (files, tags, `LEDGER.md`, `evidence/`) | Source system | HAVE / PARTIAL / MISSING status |
| SRC-4 | `CLAUDE.md`, `AGENTS.md`, `.claude/settings.json` | Policy | Agent constraints, AMB-9 |
| SRC-5 | Design docs `docs/design/S-1.md`, `docs/design/S-6.md`; `docs/requirements/backlog.md` | Specification | Story and AC IDs, §5 data, §6 rules |
| SRC-6 | Local run on 2026-12-07 (Python 3.12.12, PostgreSQL 16 in Docker, Intel macOS 15.7): `python -m pytest` 202 passed; the coverage command reported 94.34 % (coverage.py's **combined line-and-branch** total, not line coverage alone); uvicorn served `/docs`. The figures equal the M2 numbers in README.md:84-86 | Observation (session output, **not saved under `evidence/`, so unverifiable by others**) | Status of D4f, D6a, D7 |
| SRC-7 | Same session: fresh `.venv` install failed on Python 3.14 and 3.12 until a Rust toolchain was installed (mutmut 3.8 to 3.10 need `libcst>=1.9.0`, which has no macOS x86_64 wheel); port 5432 was held by a system PostgreSQL 18 | Observation | RISK-2, RISK-3, FM-7 |

### Stakeholder map

| Stakeholder | Needs | Coverage |
|---|---|---|
| Instructor (grader) | Every deliverable at `v1.0`, gradable from a fresh clone and tags; honest evidence; rubric (on Canvas) | SRC-1, SRC-2. **Rubric not read** (ASM-3) |
| Team: Gustavo Abreu (project lead) | Plan, triage, ledger integrity | This draft |
| Team: Kundan Singh (requirements lead; quality and test lead) | Testable expectations, test-strength work | Owner suggestions only |
| Team: Sandeep Garg (architecture lead) | Backend design, ADRs, architecture | Owner suggestions only |
| Classmates | 20 to 25 minute talk, live demo, Q&A | FM-11 |
| Agent tooling (Claude Code, subagents) | Bounded tasks, permissions, patch workflow | SRC-4, AMB-9 |

Owner columns below are **suggestions by role**. The team assigns owners (FINAL.md team roles, D9).

## 3. Priority scheme (triage for a 2026-12-08 deadline)

Every item in the handout is required unless it is marked optional, so priority here means **order
of work under time pressure**, not optionality.

- **P0:** graded at `v1.0`, or blocks other graded items, and cheap compared with its weight. Do first.
- **P1:** graded, needs more building. Do after P0.
- **P2:** graded but smallest marginal value per hour, or depends on P1 finishing.
- **HUMAN-ONLY:** the handout requires the team's own words or actions (section 7). The agent does
  not draft these.

The hour figures are **rough agent estimates** for the team and have not been checked. Their sum,
about 65 h before FM-2b-3, exceeds the handout's 35 to 45 h because of the new page (D5) and the
spec layer (D2c).

## 4. Requirements (expectations)

Status key, against SRC-3 on 2026-12-07:
- **HAVE:** an artifact meeting the expectation exists.
- **PARTIAL:** material exists but does not yet meet the expectation as stated.
- **MISSING:** nothing exists yet.

Every expectation is checked at the `v1.0` tag unless it says otherwise.

### D1. Follow-up and scope (FINAL.md)

| ID | Expectation (handout ref) | Verify by | Evidence | Status | Pri | Est h | Owner |
|---|---|---|---|---|---|---|---|
| FM-1a-1 | For every item in the instructor's Milestone 2 feedback, a 1 to 3 sentence response (what changed, where); or the exact text "No items." (1a) | Compare against the M2 feedback on Canvas | FINAL.md §follow-up | MISSING. The feedback is not in the repo (AMB-12) | P0 | 0.5 | Lead |
| FM-1a-2 | List of unfinished M2 items carried forward, each with what will be done (1a) | Read; cross-check README "Known limitations" and `docs/audits/mutation-summary.md` | FINAL.md | PARTIAL. Candidates: 2 surviving mutants (a concurrency-policy question and an equivalent mutant), no daily-run CLI, Stripe placeholder | P0 | 0.5 | Lead |
| FM-1b-1 | Scope: S-1 with AC-1 to AC-6 and S-6 with AC-18 to AC-22, each with 1 to 2 sentences on what works today and what does not; list extra stories, or none (1b) | Every AC ID present | FINAL.md | MISSING | P0 | 0.5 | Requirements lead |

### D2. Backend design before code

| ID | Expectation | Verify by | Evidence | Status | Pri | Est h | Owner |
|---|---|---|---|---|---|---|---|
| FM-2a-1 | `docs/backend-design.md` describes every table the two stories need (today: communities, units, users, memberships, requests, schedules, payments) with fields, types, required and unique markers, starting from §5 of both design docs (2a) | Compare with the schema in `app/db.py` and §5 of both design docs | docs/backend-design.md | MISSING (source material HAVE) | P0 | 1.5 | Architecture lead |
| FM-2a-2 | Invariants listed as INV-1, INV-2, …, starting from §6 Rules of both design docs, each with where it is enforced (database constraint, request model, or backend check). No rule is enforced only in the page (2a) | Each INV names exactly one or more enforcement points that are not the page | docs/backend-design.md | MISSING. Candidates: S-1 R1 to R5 and S-6 R1 to R5, plus schema CHECK and UNIQUE constraints | P0 | 1 | Architecture lead |
| FM-2b-1 | API contract table, one row per endpoint the stories and the page need: method, path, request body, success response and status, each error status and when it happens, AC IDs. One error shape, shown once (2b) | Every route in `app/main.py` and every call the page makes appears in the table | docs/backend-design.md | MISSING. The 6 existing routes (`app/main.py:91-204`) serve only AC-1 to AC-6 and AC-18; AC-19 to AC-22 have no endpoint (FM-2b-3). The error shape is already `{"detail": "<message>"}`. The rows for page calls depend on the page design (G-1, AMB-13) | P0 (after G-1, G-2) | 1.5 | Architecture lead |
| FM-2b-2 | `docs/openapi.json` committed, regenerated from `/openapi.json` **after the last contract change** (2b). Today the routes read the raw `Request` (`app/main.py:92,139`), so the generated file has no request-body schemas until FM-2c-1 | File matches the running app's output at v1.0 | docs/openapi.json | MISSING (small, but do it last) | P0 (last) | 0.1 | Human applies a patch |
| FM-2b-3 | (Derived, from 4b "a test per AC … over HTTP" and 5d "page → API → database") AC-19 to AC-22 can be exercised through the API. Today `run_due_payments` and `record_manual_payment` are Python functions only: S-6 §8 says manual payment "has no endpoint, authorization rule, payment-type field or audit trail" (`S-6.md:109`), and there is no daily-run CLI. Exposing them needs decisions on who may trigger a run, who may record a manual payment, and how `today` and the processor are chosen; design doc first (4e) | Contract rows exist for them, or a recorded team decision explains why not | docs/design/S-6.md, docs/backend-design.md | MISSING. Needs G-2 (AMB-15). AGENTS.md: "Build nothing beyond these decisions without asking" | P0 decision, P1 build | 3 | Architecture lead |
| FM-2c-1 | Request and response bodies use typed models that reject bad input before the logic runs (for example Pydantic) (2c) | Read routes; tests send bad bodies | app/ | **MISSING.** Validation is hand-written in `app/main.py` (`_json_object` and `isinstance` checks); no Pydantic models. See AMB-4 | P1 | 4 | Backend build |
| FM-2c-2 | Each INV is enforced where FM-2a-2 says it is (2c) | Invariant table points to real file:line or constraint | app/, schema | PARTIAL. Many rules already enforced, but not yet mapped | P1 | (in 2c-3) | Backend build |
| FM-2c-3 | FINAL.md invariant table: INV ID, enforcement (file and line, or constraint), test that tries to break it (2c, links D4 and D6) | Every INV has a row with a real test | FINAL.md | MISSING | P1 | 1 | Test lead |

### D3. Architecture and decisions

| ID | Expectation | Verify by | Evidence | Status | Pri | Est h | Owner |
|---|---|---|---|---|---|---|---|
| FM-3a-1 | `docs/architecture.md` with a diagram, saved as an image in `docs/`, of the page, API, database and any outside service (processor abstraction, payment run) (3a) | The image exists and is referenced | docs/architecture.md, docs/*.png or *.svg | MISSING | P0 | 1 | Architecture lead |
| FM-3a-2 | One paragraph following one request for one story from a click to the database and back (3a) | Matches the real code path | docs/architecture.md | MISSING. Depends on the page (FM-5) | P1 | 0.3 | Architecture lead |
| FM-3a-3 | Two or three quality attributes, each with why it matters to users (3a) | Present, and used in the ADR option tables | docs/architecture.md | MISSING. Team decides (candidates: data integrity of payments, privacy and isolation of records, ease of change) | P0 | 0.3 | Architecture lead |
| FM-3b-1 | At least 2 ADRs `docs/adr/0001-<title>.md`, …, at least one a backend decision. Each has Title and Status, Context, Options (at least 2, in a table against the 3a attributes), Decision **with who on the team decided**, and Consequences including later cost (3b) | Section checklist per ADR | docs/adr/ | MISSING. Past decisions exist to record truthfully (for example PostgreSQL without an ORM; 404 for hidden records, S-1 D3; claim-before-charge idempotency, S-6 D4 and D31); the page-serving choice is new (AMB-13) | P0 | 2 | Architecture lead |

### D4. Build the backend test-first

| ID | Expectation | Verify by | Evidence | Status | Pri | Est h | Owner |
|---|---|---|---|---|---|---|---|
| FM-4a-1 | AGENTS.md has the backend install, run and test commands (each tried on a fresh clone), the path `docs/backend-design.md`, and the rule that the agent changes the contract only after the team has changed it (4a) | Read AGENTS.md | AGENTS.md (and CLAUDE.md) | PARTIAL. Commands present; path and contract rule missing. **Human edit** (agents are denied AGENTS.md and CLAUDE.md) | P0 | 0.3 | Lead |
| FM-4a-2 | `.claude/agents/contract-checker.md` in the same format as the M2 subagents, read-only tools, never edits; for every page call it checks method, path, request fields, response fields read, and status codes handled, against `docs/backend-design.md` and the routes; each finding gives file, line, endpoint, what differs, which side should change (4a) | Tools list contains no edit or write tool | .claude/agents/ | MISSING. Agents may not change `.claude/`, so it arrives as a patch and a human applies it | P0 | 0.5 | Test lead |
| FM-4a-3 | Updated permission rules: deny `tests/api/**` like `tests/acceptance/**` (4b and 4a turn-in) | `.claude/settings.json` deny list | .claude/settings.json | MISSING. Human edit, **after** FM-4b-3 | P0 | 0.1 | Lead |
| FM-4b-1 | `tests/api/` has at least one test per AC of both stories (AC ID in each test name) and at least one test per error status code in the contract, calling the API against a real test database created fresh for each run, never the demo data (4b) | Collect tests; map names to AC IDs and contract error codes | tests/api/ | MISSING. Related tests exist in `tests/test_s1_requests.py` and `tests/acceptance/`. AC-19 to AC-22 have no endpoint to call yet (FM-2b-3). Locking before G-2 to G-5 are answered would force hand edits of locked tests later (4e) | P0 (after G-2 to G-5) | 3 | Test lead (via test-writer) |
| FM-4b-2 | Every API test reviewed: expected value recomputed from the criterion and contract; fails because the endpoint is missing, not because of a test mistake. At least 2 review changes with commit SHAs in FINAL.md (4b) | FINAL.md list with SHAs | FINAL.md | MISSING | P0 | 1 | Test lead |
| FM-4b-3 | `evidence/final/api-red.txt` is the raw output of the API test run before the build (4b) | Tool output, not edited | evidence/final/ | MISSING | P0 | 0.1 | Test lead |
| FM-4b-4 | Deny rule committed; tag `final-tests-locked` on that commit and pushed (4b) | `git tag`; `git ls-remote --tags origin` | tag | MISSING. A human pushes | P0 | 0.1 | Lead |
| FM-4c-1 | A plan made in plan mode, with a How section (files, data shapes, schema, how the page calls the API) and numbered tasks, each naming its AC or INV IDs; at least one team correction recorded with why in FINAL.md; committed as `docs/plans/backend-plan.md` **before the first build commit** (4c) | `git log` order; FINAL.md entry | docs/plans/backend-plan.md | MISSING | P1 | 1 | Architecture lead |
| FM-4d-1 | One bounded task at a time, using the handout's prompt template; prompts saved in `prompts/`; commit messages "task n: … (IDs)" (4d) | `git log`; prompts/ | commits, prompts/ | MISSING for this milestone (practice exists from M2) | P1 | 3 | Backend build |
| FM-4d-2 | `reviewer` reviews at least one finished backend task; report saved in `evidence/final/` (4d) | File exists, raw output | evidence/final/ | MISSING | P1 | 0.3 | Any |
| FM-4e-1 | Changes go design doc or backend-design.md first, then test, then code, each its own commit with a ledger entry; locked tests are edited only by hand by a team member, and the ledger names who and why (4e) | `git log` order per change | commits, LEDGER.md | n/a until a change occurs | P1 | — | All |
| FM-4f-1 | `evidence/final/green.txt`: every test passes (API tests and every M1 and M2 acceptance test) (4f) | Raw output shows 0 failed | evidence/final/green.txt | MISSING (the 2026-12-07 local run passed but was not saved, SRC-6). Note: the M1 S-1 acceptance tests (`test_ac1` to `test_ac6`) are in `tests/test_s1_requests.py`, **not** in `tests/acceptance/`, so the 4f lock check covers only S-6 | P1 | 0.2 | Test lead |
| FM-4f-2 | `git diff --stat final-tests-locked HEAD -- tests/api tests/acceptance` prints nothing, or each changed file has a hand-edit ledger entry; re-run before tagging v1.0 (4f) | Run the command at v1.0 | terminal, evidence | MISSING | P1 | 0.1 | Lead |

### D5. Connect the page without breaking it

Applies because of the team decision in §1. All items depend on the page existing (FM-5-0).

| ID | Expectation | Verify by | Evidence | Status | Pri | Est h | Owner |
|---|---|---|---|---|---|---|---|
| FM-5-0 | (Derived from the team decision) A minimal page exists for S-1 (submit and list my requests; see one request; "Not found" state) and S-6 (create and show my schedule; payment history by month). It reads and saves data only through one small data module | Open the page; inspect the module | page source | MISSING. Stack, serving and identity selection are open (AMB-13) | P1 | 5 | Page build |
| FM-5a-1 | `tests/characterization/` pins the data module before it is changed: each function's result for normal input, empty data and bad input; committed **before** any module change; bugs noted in FINAL.md, not fixed in this step (5a) | `git log` order; tests exist | tests/characterization/ | MISSING. There is no legacy module (AMB-1) | P1 | 1.5 | Test lead |
| FM-5b-1 | The module calls the API with its function names kept. If a function changes shape (for example it now returns a promise), its callers and characterization tests change in the same commit and FINAL.md says why (5b) | Diff review | commits, FINAL.md | MISSING | P1 | 1 | Page build |
| FM-5b-2 | `evidence/final/characterization-after.txt` from a run with the backend up; every difference is either an intended change listed in FINAL.md with its reason, or a bug to fix (5b) | Raw output | evidence/final/ | MISSING | P1 | 0.3 | Test lead |
| FM-5c-1 | `contract-checker` run against page, backend and contract, saved as `evidence/final/contract-check.md`; every finding answered in FINAL.md: fixed with SHA, or rejected with a one-line reason (5c) | Finding count = answer count | evidence/final/, FINAL.md | MISSING | P1 | 1 | Test lead |
| FM-5d-1 | Both stories run page → API → database; after stopping and restarting the backend and reloading the page, the data is still there (5d) | Manual run | demo, screens | PARTIAL. Persistence holds in the PostgreSQL volume (observed 2026-12-07 across an API restart, not saved); no page yet. The running server's default processor is `StripeTestProcessor`, which always raises `ProcessorUnavailable` (`app/processor.py:43-49`), so any charge a live run makes stays `Pending` until G-2 decides how the fake processor and the clock are chosen at runtime | P1 | 0.5 | Page build |
| FM-5d-2 | README "Try the story" covers both stories with the backend running, including the restart (5d) | Follow it word for word | README.md | PARTIAL. It currently shows S-6 through the acceptance-test demo script | P1 | 0.5 | Human applies a patch (README is human-only, AGENTS.md) |
| FM-5d-3 | `evidence/final/screens/`: one real screenshot per visible outcome, taken after the restart (5d) | Files exist; real captures | evidence/final/screens/ | MISSING | P2 | 0.5 | Page build |

### D6. Test strength

| ID | Expectation | Verify by | Evidence | Status | Pri | Est h | Owner |
|---|---|---|---|---|---|---|---|
| FM-6a-1 | The **committed** test configuration fails when backend line coverage is below 80 %; report saved as `evidence/final/coverage-backend.txt` (6a) | Lower the threshold to see it fail; config file | config, evidence/final/ | PARTIAL. The handout asks for **line** coverage; the 94.34 % (SRC-6, unsaved) is coverage.py's combined line-and-branch total. The gate `--cov-fail-under=80` exists only on the command line (`pytest.ini` has only `addopts = -rs`; `pyproject.toml` has no coverage settings). Where to put it has side effects (AMB-7) | P0 | 0.3 | Test lead |
| FM-6a-2 | Same gate for the stories' **frontend logic**, using that language's own tool; `evidence/final/coverage-frontend.txt` (6a) | Config and report | evidence/final/ | MISSING; it is a turn-in item. Options, not chosen: (a) a page rendered in Python by FastAPI, so the frontend logic is Python, measured by pytest-cov and characterized in pytest, with no new tool; (b) a JavaScript page, which needs Node, a test and coverage tool (**new dependency, needs team approval**), a lockfile (FM-7-2) and a README prerequisite (AMB-13) | P1 | 1.5 | Page build |
| FM-6b-1 | At least one property-based test sending a random sequence of valid and invalid **API requests** against a fresh test database and checking one INV after every request; the INV ID named in a comment (6b) | Read the test; run it | tests/ (outside locked folders) | PARTIAL. `tests/test_s6_properties.py` has two Hypothesis properties, but they drive `run_due_payments`, not API request sequences | P1 | 2 | Test lead (via test-writer) |
| FM-6c-1 | Mutation tool run on backend logic (not generated code or configuration), configuration committed, `evidence/final/mutation-backend.txt`; FINAL.md gives score = killed ÷ all mutants tested, and a survivor triage table of up to 10 (mutant, change, killing test with SHA, or a reason) (6c) | Raw output; arithmetic | pyproject.toml, evidence/final/, FINAL.md | PARTIAL. mutmut config exists, but only for `payments.py` and `db.py` with selected tests; M2 ran 30 selected mutants out of 603 (AMB-6) | P1 | 2.5 | Test lead |
| FM-6d-1 | FINAL.md traceability matrix for both stories: evidence ID, story ID, AC ID, acceptance test, API test, commit that made the story pass end to end (6d) | Every AC of both stories present | FINAL.md | PARTIAL. `docs/requirements/traceability.md:7` has Evidence ID, Story ID, AC ID, Test name and Implementation commit. The S-1 commit cells are "—" (lines 9-14), and the S-6 SHAs are implementation commits, not end-to-end ones. API test and end-to-end commit columns are missing | P1 | 0.5 | Requirements lead |

### D7. Fresh clone and release

| ID | Expectation | Verify by | Evidence | Status | Pri | Est h | Owner |
|---|---|---|---|---|---|---|---|
| FM-7-1 | README "Run it": prerequisites with versions, and **one command each** to install everything, start the whole system (page and backend), run every test, and load demo data (Makefile or `scripts/` allowed) (7) | Follow it on a fresh clone | README.md, Makefile or scripts/ | PARTIAL. README has no "Run it" heading; it has Install, Run all the tests, Run the API locally and Try the story (lines 27, 60, 90, 195). Starting takes two commands (`docker compose up -d db`, `uvicorn`). Docker is not listed as a prerequisite. **No demo-data loader exists:** `scripts/demo_s6.py` only runs the acceptance tests; a loader must call `app/seed.py` (S-1 D13 and D17) | P0 | 2 | Human applies a patch (README is human-only) |
| FM-7-2 | Pinned dependencies: a lockfile or exact versions for each language (7) | No `>=` ranges | requirements.txt, frontend lockfile | **MISSING.** All 8 Python requirements use `>=`. Changing `requirements.txt` needs human approval (AGENTS.md). Pins must be chosen with RISK-2 in mind | P0 | 0.5 | Lead |
| FM-7-3 | `.env.example` lists every setting with a placeholder; `.env` never committed (7) | Compare with `os.environ` reads in `app/settings.py`, tests and scripts | .env.example | MISSING. `.env` is already in `.gitignore`. Known settings: `COMMUNITYCONNECT_DATABASE_URL`, `COMMUNITYCONNECT_TEST_DATABASE_URL`, `COMMUNITYCONNECT_DB_SCHEMA`. Candidate: `STRIPE_TEST_KEY`, named in S-6 D20 (`S-6.md:67`) but unused by the placeholder processor; list it with a placeholder or record why it is left out | P0 | 0.2 | Any |
| FM-7-4 | `evidence/final/fresh-clone.md`: a member **who did not write the README** clones into a new folder, follows it word for word, and records commands, output and fixes (7) | Who ran it is named | evidence/final/ | MISSING. `evidence/final-verification.txt` is from M2 | P0 | 1 | Member other than the README author (**HUMAN-ONLY**) |
| FM-7-5 | Tag `v1.0` on the final commit, pushed, with a GitHub release (7) | `gh release view v1.0` | tag, release | MISSING. A human pushes | P0 | 0.2 | Lead |

### D8. Provenance ledger

| ID | Expectation | Verify by | Evidence | Status | Pri | Est h | Owner |
|---|---|---|---|---|---|---|---|
| FM-8-1 | Every AI-assisted commit from the project start to v1.0 is named by SHA in a 7-field entry; gaps from M1 and M2 added and marked "added late" (8) | Audit all commits against the ledger | LEDGER.md | PARTIAL. **80 entries** (55 headed `## Entry`, 25 headed `### Entry`; Entry 80 at `LEDGER.md:1408`). A rough grep finds 83 of the 124 commit SHAs named, so up to 41 are not named, and not every commit was AI-assisted. Many `tool` fields lack the model version or date (for example `LEDGER.md:20` "Opus, 2026-11-03"). Two prompt paths are broken: `LEDGER.md:950` cites `prompts/65-Finalize-S-6-Open-Questions.md` and `:982` cites `prompts/70-Milestone-2-Gap-Check.md`; the files present are `65-S6-gap-check-2.md` and `70-S6-Gap-Check-Triage.md`. **An audit is needed** (AMB-8) | P0 | 3 | Lead |
| FM-8-2 | An entry for every agent task this milestone: backend design and ADR-option drafts, each test-writer, reviewer and contract-checker run, each build task, the 5b swap, and AI help with diagrams, slides or the report (8) | Entry per task | LEDGER.md, prompts/ | MISSING (ongoing). Includes this expectations draft if it is applied | P0 | ongoing | All |
| FM-8-3 | The subagent's name is in `tool` whenever a subagent did the work (8) | grep | LEDGER.md | HAVE in practice (M2); keep it | P0 | — | All |
| FM-8-4 | At least 5 new entries whose `review` names a specific change or rejection; at least 3 whose `risk` names something specific still unverified ("None" is not allowed) (8) | Count | LEDGER.md | MISSING (new entries) | P0 | — | All |
| FM-8-5 | FINAL.md: three best review catches from the whole project, each with entry number, what the AI produced, what was caught, how, and the consequence avoided (8) | Each refers to a real entry | FINAL.md | MISSING. Candidate material in M2 entries | P0 | 1 | Lead (team chooses) |

### D9. FINAL.md

| ID | Expectation | Verify by | Evidence | Status | Pri | Est h | Owner |
|---|---|---|---|---|---|---|---|
| FM-9-1 | FINAL.md at the repo root with, **in this order**: deliverable → paths and tags table; team roles (who led backend design, backend build, page connection, test strength, report, presentation); D1; invariant table (2c); API-test changes (4b) and plan changes (4c); characterization findings and intended changes (5a, 5b) and contract-check answers (5c); mutation score and survivors (6c) and traceability (6d); three review catches (8); backup demo video link (11b) | Section order checklist | FINAL.md | MISSING | P0 (skeleton) | 1.5 | Lead |

### D10. Final report

| ID | Expectation | Verify by | Evidence | Status | Pri | Est h | Owner |
|---|---|---|---|---|---|---|---|
| FM-10-1 | `docs/final-report.pdf`, 12 to 15 pages (title, references and appendices not counted; figures count), 11 or 12 pt, 1-inch margins, sections in the handout's order (Problem … Contributions); points to files, commits and ledger entries; also uploaded to Canvas (10) | Page count, section list | docs/final-report.pdf | MISSING. Much material exists in MILESTONE2.md and docs/ | P0 | 8 | Report lead |
| FM-10-1a | Required report content beyond the headings (10): one feature traced from prompt → ledger entry → commit → passing test (Building with AI); the postmortem's risk table (risk, likelihood, impact, response); 3 to 5 features to build next; a contributions table of who led and who reviewed each part | Checklist | report | MISSING | P0 | (in 10-1) | Report lead |
| FM-10-2 | The postmortem section is **the team's own words**; AI may only polish wording, and the report says so if it did (10, AI policy) | Ledger and disclosure | report, LEDGER.md | MISSING | P0 | (in 10-1) | **HUMAN-ONLY** |

### D11. Presentation and live demo

| ID | Expectation | Verify by | Evidence | Status | Pri | Est h | Owner |
|---|---|---|---|---|---|---|---|
| FM-11-1 | `docs/final-slides.pdf` committed and uploaded to Canvas before the session; readable on a shared screen (large type, few words, one idea per slide) (11b) | File exists | docs/final-slides.pdf | MISSING | P0 | 4 | Presentation lead |
| FM-11-1a | Every slide claim about the project shows where the proof is: a file path, test name, commit or ledger entry number; real work, not mock-ups (11b) | Slide-by-slide check | slides | MISSING | P0 | (in 11-1) | Presentation lead |
| FM-11-2 | A 20 to 25 minute talk in the 10 parts and order of the 11a table; every member presents at least one part besides Contributions and speaks in Contributions (11a, 11b) | Rehearsal with a timer, at least twice | — | MISSING | P0 | 2 | All (**HUMAN-ONLY** delivery) |
| FM-11-3 | Live demo of both stories end to end following "Try the story", with at least one empty or error state and a backend restart showing persistence; system started at v1.0 with the README command and demo data loaded (11a part 6, 11b) | Dry run | — | MISSING. Depends on FM-5 and FM-7-1 | P1 | 0.5 | Page build |
| FM-11-4 | Part 7 shows one time a permission rule or locked test stopped the agent (11a) | Real evidence | evidence/ | HAVE. `evidence/permission-denied.md` (M2). A second instance on 2026-12-07 (a write blocked by `blockWritesOutsideWorkingDirectories`) was **not captured** as tool output, so it does not count unless it is reproduced and saved | P0 | — | Presenter |
| FM-11-5 | Backup demo video, 3 to 6 minutes, recorded before the session, linked in FINAL.md, played only if the live demo fails (11b) | Link works | FINAL.md | MISSING | P1 | 1 | Any (**HUMAN-ONLY** recording) |
| FM-11-6 | Q&A answered from the members' own understanding without AI; any member may be asked about any part (11c, AI policy) | — | — | — | — | — | **HUMAN-ONLY** |
| FM-11-7 | Session setup: screen sharing, terminal font size and browser zoom tested beforehand; other windows closed and notifications off (11 intro, 11b) | Dry run | — | MISSING | P1 | 0.3 | Presenter |
| FM-11-8 | Every member attends the whole session, not only the team's slot (11b; mandatory under the syllabus) | — | — | — | P0 | — | **HUMAN-ONLY**, all |

### D12. Individual

| ID | Expectation | Evidence | Status | Owner |
|---|---|---|---|---|
| FM-12-1 | Each member's signed and dated contribution statement in four labeled parts; each of the first three names at least one file path, SHA or ledger entry from this milestone; submitted on Canvas. Own words: AI may polish wording only, and the statement must say so. The same rule applies to what each member says in the talk's Contributions part | Canvas (template at `docs/contribution-statement-TEMPLATE.md`) | MISSING | **HUMAN-ONLY**, each member |
| FM-12-2 | Each member's confidential teammate evaluation on Canvas | Canvas | MISSING | **HUMAN-ONLY**, each member |

### Turn-in and policy

| ID | Expectation | Status |
|---|---|---|
| FM-TI-1 | Team Canvas submission: repository URL, plus `docs/final-report.pdf` and `docs/final-slides.pdf` uploaded as files | MISSING |
| FM-TI-2 | At `v1.0` the repo contains every path in the handout's turn-in table (FINAL.md; backend-design.md and openapi.json; architecture.md, diagram, adr/; AGENTS.md, CLAUDE.md, rules, contract-checker; tests/api/; backend-plan.md, prompts, task commits; tests/characterization/; README Run it and Try the story; coverage thresholds, property test, mutation config; lockfiles and .env.example; LEDGER.md and prompts/; both PDFs; the 10 `evidence/final/` items; tags `final-tests-locked` and `v1.0` and the release) | MISSING (checklist for the final audit) |
| FM-POL-1 | Evidence files are the tools' own unedited output and real recordings; ledger entries are never invented | Ongoing |
| FM-POL-2 | `.env` and keys are never committed | HAVE (`.gitignore`); keep it |
| FM-POL-3 | A coding agent is required: Claude Code or Antigravity CLI is used for the API tests, the build, the review and the contract check, and the ledger shows it (AI policy) | MISSING for this milestone. Relevant because M2 entries record ChatGPT doing implementation work (`LEDGER.md:580-612`) |

## 5. Specification assurance (process invariants and ordering)

The handout's ordering rules are the invariants that the git history must show. Each is checked with
`git log --reverse --format='%h %ad %s' --date=iso -- <path>` at v1.0.

| ID | Invariant / precondition | Postcondition / check |
|---|---|---|
| SEQ-1 | `docs/backend-design.md` is committed before any build commit for this milestone (D2 "before any code") | Its first commit precedes the first `task n:` commit |
| SEQ-2 | `tests/api/` and `evidence/final/api-red.txt` are committed, then the deny rule, then the tag `final-tests-locked` | Tag points to the deny-rule commit; red output predates it |
| SEQ-3 | `docs/plans/backend-plan.md` is committed before the first build commit (4c) | As in SEQ-1 |
| SEQ-4 | Characterization tests are committed before any change to the data module (5a) | First `tests/characterization/` commit precedes the module's first changing commit |
| SEQ-5 | Contract or requirement changes go design doc, then test, then code, in separate commits with ledger entries (4e) | Per change |
| SEQ-6 | Locked tests are unchanged since `final-tests-locked`, or each change has a hand-edit ledger entry; checked before v1.0 (4f) | `git diff --stat final-tests-locked HEAD -- tests/api tests/acceptance` |
| SEQ-7 | Screenshots are taken after a backend restart (5d) | Recorded in README or evidence |
| SEQ-8 | Everything graded (FINAL.md with the video link, both PDFs, evidence) is committed before `v1.0` is tagged | `git ls-tree v1.0` contains every FM-TI-2 path |
| SEQ-9 | Test first: `tests/api/`, `api-red.txt` and the `final-tests-locked` tag all come before the first build commit (4b to 4d) | Tag precedes the first `task n:` commit |
| SEQ-10 | Under 5b, a data-module function whose shape changes is changed in the same commit as its callers and its characterization tests | Per commit |
| SEQ-11 | The design doc changes in G-1 and G-2 (S-6 D10; endpoints for the payment run and manual payment) are committed before the contract rows, tests or code that depend on them (4e) | `git log` order |

Exception behavior: if a check fails at v1.0, fix it forward and re-tag only if `v1.0` has not yet
been pushed. Moving a pushed tag rewrites what the instructor grades and needs a team decision.

## 6. Ambiguities and conflicts (do not resolve without the named authority)

| ID | Issue | Plausible readings | Question / authority |
|---|---|---|---|
| AMB-1 | 5a "pin it first" assumes a legacy data module from M1 and M2. CommunityConnect has none, and the page is new | (a) Build the page first on an in-memory or localStorage module, commit it, characterize it, then swap it to the API (faithful to the sequence, extra work); (b) build the module against the API directly and characterize that; (c) treat `app/db.py` as the "legacy" module | Instructor. Until answered, the team picks one and states the deviation in FINAL.md |
| AMB-2 | 4b wants API tests that fail "because the endpoint is missing". For S-1 (AC-1 to AC-6) and AC-18 the endpoints already exist, and the handout says "do every step below that it does not already meet". For AC-19 to AC-22 there is no endpoint (FM-2b-3), so "red because missing" applies directly once G-2 is decided | (a) For existing endpoints: red only for new work (typed-model 422s, INV checks, contract error codes not yet produced), with tests of existing behavior green from the start and the reason recorded; (b) write every test before any new or changed endpoint, and have api-red show the failing ones | Instructor or test lead |
| AMB-3 | "Call your API over HTTP": FastAPI `TestClient` is in-process, not a socket | Its Tools paragraph endorses `TestClient` for API tests → treat as satisfying | Test lead (low risk) |
| AMB-4 | Typed models (2c) versus the existing error contract: FastAPI's default 422 body is a list of errors, which breaks "one error shape". Existing tests **do** assert the messages, in unlocked files (`tests/test_s1_requests.py:263`, `tests/test_s6_payments.py:423-452`); the locked `tests/acceptance/` asserts no 422 bodies. AGENTS.md forbids changing any test's expected value | (a) Pydantic models plus a handler that maps validation errors to the existing `{"detail": "<message>"}` bodies; (b) keep the hand validation and argue that it is the spec layer | Architecture lead; contract change → design doc first (SEQ-5) |
| AMB-5 | The handout defaults to SQLite; the repo uses PostgreSQL in Docker. "Start locally with one command" must cover the database, API and page | Compose for everything, or a `make run` / script that starts the db, API and page | Team (ADR candidate) |
| AMB-6 | Mutation score "killed ÷ all mutants the tool tested". The M2 run was a selected 30 of 603; "backend's logic" scope is unstated | (a) Full run over the logic modules (`payments.py`, `db.py`, `access.py`, `main.py`), with time cost; (b) a stated subset, with the scope in FINAL.md | Test lead |
| AMB-7 | "Committed coverage threshold": the natural place (`addopts` in `pytest.ini`) is in the agent-locked scope, and each option has side effects. `--cov-fail-under` in `pytest.ini` would also apply to mutmut runs (`pyproject.toml` copies `pytest.ini` and runs a subset of tests) and to single-file runs, and could fail them. `[tool.coverage.report] fail_under` takes effect only when `--cov` is passed, so plain `python -m pytest` would not be gated. The `.claude/settings.json` allow list hard-codes the current coverage command | A human edits `pytest.ini` and adjusts the mutmut test arguments; or `pyproject.toml` `fail_under` plus a documented test command that passes `--cov` | Team |
| AMB-8 | "Every AI-assisted commit" requires classifying 124 commits; commit authorship (Kundan Singh, Sandeep Garg, one `KKS071`) does not show AI assistance | Use the ledger, prompts and members' recollection; mark late additions | Lead |
| AMB-9 | **Agent authorization and throughput.** The handout's 4a is addressed to the team, not the agent, and the patch-only workflow is compatible with the handout if humans apply the patches. The limits that matter:<br>• CLAUDE.md's source of truth names `handout/CS690_Milestone2_Handout.pdf` (that folder is not in the tree) and not this handout, and it says "Do not modify application code, tests…".<br>• `.claude/settings.json` uses `defaultMode: dontAsk` and allows only `Edit(./agent-patches/**)` and two exact pytest commands, so the agent cannot run `pytest tests/api` (for api-red.txt), mutmut or uvicorn, or write outside `agent-patches/`.<br>• AGENTS.md:67-73 makes `docs/`, README.md, requirements.txt, LEDGER.md, `prompts/` and `evidence/` human-only, so backend-design.md, the architecture doc, ADRs, the plan, openapi.json and both README sections all arrive as patches a human applies | Humans update CLAUDE.md (source of truth, task authorization) and the allow list for the final milestone; or keep patch-only and plan human apply time | Team. CLAUDE.md rule: "If instructions conflict, stop and ask" |
| AMB-10 | Deadline: Canvas says due 2026-12-08 5 pm; the presentation session date is not in the handout | — | Instructor or Canvas |
| AMB-11 | "Load demo data" with one command, while S-1 D13 and D17 allow creating data only through `app/seed.py` | A loader script in `scripts/` that only calls `app/seed.py` functions and the API complies | Team |
| AMB-12 | The instructor's Milestone 2 feedback (needed for 1a) is not in the repository | — | Lead (Canvas) |
| AMB-13 | Page stack and serving: the API has no CORS configuration or static-file serving, so a page served from another origin cannot call it; serving the page from FastAPI changes `app/`. Identity has no login (`X-User-Id`), so the page needs a user selector | Static files served by FastAPI; a page rendered in Python by FastAPI (see FM-6a-2); or a dev server plus CORS. A framework or JavaScript toolchain is a new dependency and needs approval | Architecture lead (ADR) |
| AMB-14 | The team's page decision (§1) conflicts with S-6 D10 "no user interface is built" (`S-6.md:62`) and README.md:190. The design doc is the source of truth | Amend S-6 D10 (and S-1 if needed) by human decision, then build | Team; design doc first (SEQ-11) |
| AMB-15 | AC-19 to AC-22 depend on functions with no endpoint (payment run, manual payment; `S-6.md:109`), and the running server's processor is the always-unavailable Stripe placeholder (`app/processor.py:43-49`) with the real clock | (a) Add endpoints (who may trigger a run or record a manual payment; how `today` is supplied) and runtime selection of the fake processor and clock for local and demo use; (b) keep them as functions and record why AC-19 to AC-22 have no API test or page flow, accepting the gap against 4b and 5d | Architecture lead and team; design doc first |
| AMB-16 | The handout refers to "a suggested schedule … at the end" and "The Optional Work section at the end", but the .docx has neither | They may be on Canvas or in another file; the schedule may answer AMB-10 | Lead (Canvas) |

## 7. Assumptions

| ID | Assumption | Owner | Impact if wrong | Confirm by | Stop condition |
|---|---|---|---|---|---|
| ASM-1 | `TestClient` satisfies "over HTTP" | Test lead | tests/api must start a server | Handout Tools paragraph | Instructor says otherwise |
| ASM-2 | PostgreSQL in Docker counts as a "stack your team can start with one command" | Architecture lead | Re-platform to SQLite | Handout: "use any stack" | Fresh-clone check fails without Docker |
| ASM-3 | Priorities are inferred; **the Canvas rubric was not read** | Lead | Mis-triage | Read the rubric | Rubric weights differ materially |
| ASM-4 | No new stories; S-1 and S-6 design docs stay the source of truth | Requirements lead | Scope creep | Team | — |
| ASM-5 | Payment tokens are synthetic test strings; no real card or bank data is stored | Lead | Data-handling duty | S-6 §5, CLAUDE.md | Any real token appears |
| ASM-6 | Owner suggestions follow README roles (Gustavo lead; Kundan requirements, quality and test; Sandeep architecture) | Lead | Wrong assignment | FINAL.md team roles | Team reassigns |

## 8. Data classification, privacy, other maturity checks

- **Data touched.** `users` holds only an identity column (no names or emails): no ordinary PII is
  stored. Payment data: opaque processor tokens (never returned by the API, S-6 §5), amounts and
  statuses, all synthetic (financial data, test-only). Secrets: local database credentials only
  (`postgres`/`postgres` defaults) → `.env.example` placeholders. No PHI, education, minor,
  biometric or employment data.
- **Privacy owner.** The team. Access isolation (404 for hidden records, S-1 R2) is the main privacy
  property and an INV candidate.
- **Jurisdiction overlays.** Not triggered: a course project with synthetic data and no real
  payments.
- **Accessibility (new page).** Not required by the handout. Recommended P2: labelled form controls,
  keyboard operation, readable on a shared screen (11b). Ask before adding it to scope.
- **Contracts.** The API contract (FM-2b-1) and `openapi.json` (FM-2b-2) are the contract
  artifacts; `contract-checker` (FM-5c-1) verifies them.
- **Migration.** `init_db` adds columns with additive `ALTER … IF NOT EXISTS`. Persistence across
  restarts relies on the `pgdata` volume. `docker compose down -v` deletes the data: document it in
  "Run it".
- **Observability.** Uvicorn logs only. Not required.
- **Approved stack.** `requirements.txt` is the allowed dependency list. Any frontend tooling
  (test runner, coverage, framework) is a new dependency and needs team approval.
- **CI/CD, static analysis, security.** Optional and not graded. An existing `security-reviewer`
  subagent and `evidence/headless-review.json` could support optional work.

## 9. Risks and technical debt

| ID | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| RISK-1 | Scope (about 65 h estimated, plus FM-2b-3) exceeds the time left before 2026-12-08 5 pm | High | High | Triage by priority; confirm the deadline (AMB-10); a stated partial delivery beats fabricated completeness |
| RISK-2 | Fresh clone on an Intel Mac fails: mutmut needs `libcst>=1.9.0`, which has no macOS x86_64 wheel, and building it needs Rust (SRC-7). On Python 3.14 no wheel exists either | Medium (one member hit it) | High for FM-7-4 | Pin versions deliberately; document Rust or the supported Python in Run it; or split dev-only tools into a separate requirements file (team decision) |
| RISK-3 | Port 5432 is taken by a local PostgreSQL install, so `docker compose up` fails (SRC-7) | Medium | Medium | Troubleshooting note in Run it; or make the host port configurable |
| RISK-4 | Unpinned dependencies drift: the newest Starlette already warns that `httpx` with `TestClient` is deprecated | Medium | Medium | FM-7-2 pins |
| RISK-5 | Typed-model migration (FM-2c-1) changes 422 error bodies and breaks the unlocked tests that assert those messages, whose expected values AGENTS.md forbids changing | Medium | High | AMB-4 decision first; keep the existing bodies; run all tests before and after |
| RISK-8 | AC-19 to AC-22 cannot be shown through the page or API without new endpoints and runtime fake-processor and clock selection (AMB-15); a live demo of them would show charges stuck `Pending` | High | High for 4b, 5d and the demo | Decide G-2 first |
| RISK-6 | Ledger gaps across 124 commits are found late | Medium | High (the handout calls the ledger the most important deliverable) | Start the FM-8-1 audit at P0 |
| RISK-7 | Agent policy (patch-only, CLAUDE.md) slows the 4d build tasks | High | Medium | Resolve AMB-9 first |

## 10. Readiness summary

- **Requirements readiness: BLOCKED** for the contract (FM-2b-1), the locked API tests (FM-4b),
  the page (FM-5) and the demo until this **decision gate** is answered. Locking tests first and
  deciding later would force hand edits to locked tests under 4e.

  | Gate | Decision | AMB | Who decides |
  |---|---|---|---|
  | G-1 | Amend S-6 D10 (and S-1 if needed) to allow a page, and choose how it is served and built | AMB-14, AMB-13, AMB-1 | Team (design doc), architecture lead (ADR) |
  | G-2 | Expose the payment run and manual payment over the API, and how the fake processor and clock are chosen at runtime; or record why not | AMB-15 | Architecture lead and team |
  | G-3 | What "red" means for endpoints that already exist | AMB-2 | Test lead or instructor |
  | G-4 | Typed models and the error-body contract | AMB-4 | Architecture lead |
  | G-5 | Agent authorization for the final milestone (CLAUDE.md source of truth, allow list, patch-only) | AMB-9 | Team |
  | G-6 | Confirm the deadline and the presentation date; find the missing schedule and Optional Work sections | AMB-10, AMB-16 | Lead (Canvas or instructor) |

  These can start before the gate because they are documentation only: FM-1a, FM-1b, FM-2a,
  FM-3a-1, FM-3a-3, ADRs for past decisions (FM-3b-1), FM-7-2, FM-7-3, the FM-8-1 ledger audit,
  and the FM-9-1 skeleton.
- **Completeness against SRC-1.** Complete for the text received. The handout's referenced
  schedule and Optional Work sections are absent (AMB-16).
- **P0 coverage.** 71 expectation rows in all, 38 of them P0: 2 HAVE (FM-8-3, FM-11-4), 5 PARTIAL
  (FM-1a-2, FM-4a-1, FM-6a-1, FM-7-1, FM-8-1), 30 MISSING, and 1 human action with no artifact
  (FM-11-8).
- **Elicitation and stakeholders.** Instructor covered through the handout; rubric not read
  (ASM-3). Team owners are suggestions only.
- **Requirement quality.** Each item quotes the handout section it comes from; ambiguities are
  logged in §6 rather than resolved.
- **Scenario coverage.** Story scenarios are those of AC-1 to AC-6 and AC-18 to AC-22. Demo
  scenarios: happy path, an empty or error state, and a restart (FM-11-3).
- **Specification assurance.** Process invariants SEQ-1 to SEQ-8 and their exception rule are
  defined. Product INV rules are deferred to `docs/backend-design.md` (FM-2a-2).
- **Data classification and privacy.** Done (§8); no regulated data; the team is the privacy owner.
- **Jurisdiction overlays.** Not triggered.
- **Product, accessibility, contract, migration, observability.** Contract → FM-2b, FM-5c;
  accessibility optional (P2); migration and observability notes in §8.
- **Technical delivery.** Approved stack: `requirements.txt`. Coverage 94.34 % backend but not gated
  in committed config. Frontend coverage absent. CI/CD optional. Configuration and keys:
  `.env.example` missing. Debt: unpinned dependencies, a deprecation warning, RISK-2 and RISK-3.
- **Open questions and approvers.**
  - Instructor: AMB-1, AMB-2, AMB-10.
  - Architecture lead: AMB-4, AMB-5, AMB-13, AMB-15.
  - Test lead: AMB-3, AMB-6, AMB-7.
  - Team lead and team: AMB-8, AMB-9, AMB-11, AMB-12, AMB-14, AMB-16.
- **Evidence IDs added.** SRC-1 to SRC-7 (this file). No `E-` evidence IDs in
  `docs/requirements/evidence-log.md` were added or changed.

## 11. Independent review record

`agentic-sdlc:review-agent`, read-only, 2026-12-07. It returned 23 findings: 11 it called
blocking and 12 minor. The main agent checked the major claims against the repo and the .docx
before accepting them (ledger heading counts, the backlog cut line, S-6 D10 at `S-6.md:62`, the
manual-payment text at `S-6.md:109`, ChatGPT entries at `LEDGER.md:580-612`, the uncommitted
`.claude/settings.json` change, and the handout's missing sections). All 23 were incorporated.

Disagreements and notes:
- **Finding 13** (SRC-6 unverifiable). Partly disputed: the 2026-12-07 run did happen in the
  session, but it was not saved as tool output, so the reviewer is right that it is not evidence.
  SRC-6 now says so.
- **Reviewer process.** It ran one network read (`git ls-remote --tags origin`) against its
  instructions. It reported this itself; the command is read-only and its output was discarded.
- **Uncommitted change.** The uncommitted `.claude/settings.json` change was not made by the agent
  in this session; a team member should confirm it is intended.
