# Prompt 160 — FINAL.md No Longer Says 5d Is Not Done

## Objective

After the 5d screenshots (Entry 148) and the 6d column (Entry 149) were committed, three places in
`FINAL.md` still said 5d was not done. Bring them in line with what exists, without claiming more
than the screenshots show.

## Execution

- Date: 2026-12-18.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent; no subagents.
- Human: Gustavo Abreu.
- Outputs: `AGENT-177` (`FINAL.md`); `AGENT-178` (Entry 150); `AGENT-179` (this prompt).
  `AGENT-176` is an empty file left by a failed first attempt; it was not applied and should be
  deleted.

## 1. Human prompts (verbatim)

The instructor's feedback that started the session is quoted in
`prompts/156-PROD-5b-Characterization-Isolated-Rerun.md`, section 1; the line followed up here is:

> - No end-to-end evidence: no screenshots after a restart, and "Try the story" covers only S-6 without the page (5d).

> fix the three FINAL.md places that still say 5d isn't done

> apply AGENT-177, draft Entry 150 and prompt 160, and commit

## 2. What was done

1. Found the three places: §1 row 5d ("NOT DONE YET … `evidence/final/screens/` does not exist"),
   the §1b story summary ("End-to-end run and screenshots (5d) not done" for S-1 and S-6), and the
   §6 5d section ("NOT DONE YET (the team's run)"); also the remaining-items row for §6 5d.
2. Checked the README as it is now, because the feedback was about `v1.0`: README §4 "Run it"
   (`9ef965e`, Entry 145) walks through both stories in the page and says data stays in the Docker
   volume, but has no explicit restart step.
3. Drafted the new text: §1 row 5d done but not yet reviewed; §1b "No failure seen" with the ACs
   shown, partly shown and not shown (from §7 6d); §6 5d a table of the five screenshots, the
   limits from Entry 148 and the README note; the remaining-items row lists the review and the two
   open decisions. The "Facts the team can build on" bullets were left unchanged.
4. The first attempt stopped on a wrong search string ("call the API" where the file reads "calls
   the API") after the shell had created an empty `AGENT-176`; the agent wrote `AGENT-177` instead
   of reusing it, as the patch rules require.
5. After approval, applied `AGENT-177`, then `AGENT-178` and `AGENT-179`, and committed.

## 3. Open for the team

- Review the new `FINAL.md` text and name the reviewer in Entry 150.
- Decide whether README §4 needs an explicit restart step.
- Decide whether to update the §6 5d bullet that cites Entry 104 ("`make run` and `make demo-data`
  had not been run end to end yet").
- Delete the empty `agent-patches/AGENT-176-PROD-5d-final-md-status.patch`.
