# Prompt 91 — FINAL-01: Final Milestone Expectations via the AISE Pipeline

## Objective

Turn the CS 690 Final Project Milestone handout into measurable, ranked expectations for
CommunityConnect (stories S-1 and S-6), using the team lead's AISE pipeline (the `agentic-sdlc`
Claude Code plugin), with an independent review of the result.

## Execution

- Date: 2026-12-07.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Skill: `agentic-sdlc:requirements` 0.3.4 (AISE Stage 1).
- Subagent: `agentic-sdlc:review-agent` (read-only).
- Human: Gustavo Abreu, in a single Claude Code session.
- Output: `agent-patches/AGENT-24-FINAL-milestone-expectations-v2.patch`, applied on branch
  `docs/final-milestone-expectations`, adding `.agentic-sdlc/artifacts/01-requirements.md`.

## 1. Human prompt (verbatim)

> I would like to see if we can leverage my aise pipeline to help me build the expectations of this "
>
> FA26-CS690101
> Final Project Milestone
>
> Final Project Milestone
> Due Tuesday by 5pm Points 100 Submitting a text entry box or a file upload Available Nov 25 at 12am - Dec 8 at 5pm
> Please read the attached document below for Final Project Milestone Deliverables:
>
> CS690_Final_Milestone_Handout.docx
>
> CS690_Final_Milestone_Handout.docx
>
> Alternative formats
>
> "

The handout was not attached. After the human replied "try again", the agent found it at
`~/Downloads/CS690_Final_Milestone_Handout.docx` and converted it to text with `textutil`.

## 2. Human decisions in the session (answers to the agent's questions)

| Question | Answer |
|---|---|
| The handout's Deliverable 5 assumes a page from Milestones 1 and 2, but CommunityConnect is API-only. How should the expectations treat this? | Plan a minimal page |
| Where should the expectations document go? | Patch, AISE path (`.agentic-sdlc/artifacts/01-requirements.md`) |
| Given the Dec 8, 5 pm deadline, should the expectations be ranked for triage? | Yes, rank for tomorrow |

Later human messages, verbatim:

- "show me the draft while the review runs"
- "Please make sure to use feature branches to track the work being done and we will merge these as time goes by, it is really important to make sure that we follow the process also"
- Authorized, by answering the agent's question: create the branch, apply the v2 patch, draft the ledger text, commit. The uncommitted `.claude/settings.json` change was marked "Intended, keep local".
- "write the full prompt file and ledger entry for me"

## 3. Skill invocation by the main agent (verbatim arguments)

`agentic-sdlc:requirements`, args:

> Plan only (no files written yet): derive measurable, testable expectations for the CS690 Final Project Milestone handout (~/Downloads/CS690_Final_Milestone_Handout.docx) applied to the CommunityConnect repo (stories S-1 and S-6).

## 4. Subagent prompt: `agentic-sdlc:review-agent` (verbatim)

```text
Read-only review. Do not edit, write, or create any file. Do not run tests, git commands that change state, network calls, or installs.

Context: CommunityConnect (repo root /Users/gustavoabreu/njit/cs690/communityconnect, branch main at ecd4b82) is a CS 690 course project: FastAPI + PostgreSQL (psycopg 3, no ORM), API-only, two built stories S-1 (AC-1..AC-6) and S-6 (AC-18..AC-22). The instructor's Final Project Milestone handout text is at /private/tmp/claude-501/s/974257416938/scratchpad/final-handout.txt. A draft "expectations" requirements artifact derived from that handout is at /private/tmp/claude-501/s/974257416938/scratchpad/pkg/.agentic-sdlc/artifacts/01-requirements.md. The team has decided to build a minimal page (the project has had no frontend). Deadline is 2026-12-08 5pm.

Review the draft for:
1. Coverage: every "Turn in" item and every requirement in handout deliverables 1-12, the turn-in table, and the AI policy maps to at least one FM-* expectation. List anything missing or misquoted, citing the handout section.
2. Status accuracy: for each FM-* row whose status is HAVE or PARTIAL, and for a sample of MISSING rows, verify the claim against the actual repository (read files, use read-only git like `git tag`, `git log`, `git ls-files`). Examples to verify: no Pydantic models in app/; coverage gate not in committed config (pytest.ini, pyproject.toml); tests/test_s6_properties.py does not drive API request sequences; mutmut config scope in pyproject.toml; requirements.txt unpinned; .env in .gitignore; evidence/permission-denied.md exists; traceability.md columns; README "Try the story"/"Run it" content; AGENTS.md command and backend-design mentions; LEDGER.md entry count vs commits.
3. Priority sanity: anything ranked P1/P2 that blocks a P0, or ordering constraints (SEQ-*) that contradict the handout.
4. Ambiguities (AMB-*): any you think are mis-stated, or real ambiguities/conflicts missing (including with CLAUDE.md / AGENTS.md / .claude/settings.json).
5. Any claim in the draft that is unsupported or overstated.

Report findings as a numbered list, each with: FM/AMB/SEQ ID (or "new"), severity (blocking = would mislead the team or misstate the handout; minor = wording/precision), what the draft says, what is actually true with file:line or handout section evidence, and a suggested correction. Do not rewrite the document. End with a one-line verdict.
```

## 5. Result summary

- Draft: 65 expectations, readiness READY_WITH_QUESTIONS.
- Review: 23 findings (11 blocking, 12 minor). The main agent re-checked the major claims and
  incorporated all 23. Final: 71 expectation rows (38 P0), readiness **BLOCKED** for the
  contract, API tests, page and demo until decision gate G-1 to G-6 is answered. The artifact's
  §11 records the review and one partly disputed finding.
- Process notes: the review-agent ran one read-only network command (`git ls-remote`) against its
  instructions and reported it. The first patch file
  (`agent-patches/AGENT-24-FINAL-milestone-expectations.patch`) was malformed and was not
  overwritten; the `-v2` patch replaced it.
