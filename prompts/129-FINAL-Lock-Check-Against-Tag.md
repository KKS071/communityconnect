# Prompt 129 — Lock Check Against the Pushed `final-tests-locked` Tag (Deliverables 4b, 4f)

## Objective

Record the following, now that the tag exists on GitHub:
- that `final-tests-locked` is pushed to the team's repository and points at the lock commit;
- that the lock check passes against the tag itself.

Entries 107 and 118 had to run the check against `929b9ec`, because the tag did not exist yet.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Human: Gustavo Abreu. He pushed the branch and the tag.
- Outputs:
  - `evidence/final/lock-check-tag.txt`;
  - `AGENT-111` (this prompt and Entry 119).

## 1. Human prompts (verbatim)

> I pushed the tag again, check it

> yes, add the ledger entry

## 2. How it was done

1. **Pushing.**
   - Gustavo's first push of the branch was refused with 403, because the account had no write
     access.
   - After he was given write access, the branch was pushed and PR #15 opened.
   - The first tag push did not reach GitHub; the second did.
2. **The check.** The agent confirmed the tag with `git ls-remote` and the GitHub API, fetched the
   tags, and ran the lock check against the tag. Its output, with the commands, is saved in
   `evidence/final/lock-check-tag.txt`.
