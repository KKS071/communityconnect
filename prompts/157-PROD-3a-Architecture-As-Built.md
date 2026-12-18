# Prompt 157 — 3a Architecture Document and Diagram Show the System as Built

## Objective

Answer the instructor's final-milestone feedback on handout 3a ("The architecture document and
diagram still show the page and new endpoints as planned"): make `docs/architecture.md` and
`docs/architecture.svg` describe the system as built at `v1.0`, without changing their
final-milestone scope.

## Execution

- Date: 2026-12-17 and 2026-12-18.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent; no subagents.
- Human: Gustavo Abreu.
- Outputs: `AGENT-164` (`docs/architecture.md`, `docs/architecture.svg`); `AGENT-167` (Entry 147);
  `AGENT-168` (this prompt). `AGENT-166` was a first draft of Entry 147 whose checks and risk
  fields were wrong; it is superseded by `AGENT-167` and was not applied. `AGENT-165`
  (`AGENTS.md`, feedback 4a) was drafted in the same request and is not part of this task: it
  waits for a fresh-clone check by a team member.

## 1. Human prompts (verbatim)

The instructor's feedback that started the session is quoted in
`prompts/156-PROD-5b-Characterization-Isolated-Rerun.md`, section 1; the line answered here is:

> - The architecture document and diagram still show the page and new endpoints as planned (3a).

> draft the architecture.md and AGENTS.md patches

> apply AGENT-164 and draft its ledger entry

> apply AGENT-167 and draft prompt 157

## 2. What was done

1. Found every "planned" marker: in `docs/architecture.md`, the note under the diagram, the `*`
   markers in the Mermaid diagram (`payment-runs`, `manual-payments`, `load_demo_data.py`,
   `tests/api`) and their footnote, and the page and `models.py` in the parts list; in
   `docs/architecture.svg`, the legend, the dashed page box, and the labels for the page,
   `models.py`, `POST /payment-runs`, `manual-payments`, `tests/api` and the demo loader.
2. Checked what exists against the code: the route decorators and the `/app` `StaticFiles` mount
   in `app/main.py`, `app/models.py`, `web/`, `scripts/load_demo_data.py`, `tests/api/`.
3. Drafted `AGENT-164`: removed every "planned" marker; dashed boxes and dotted arrows now mean
   development- or setup-only paths (the Vite proxy and the demo loader); the footnote says
   `POST /payment-runs` exists only in demo mode (S-6 D36) and names D37 for manual payments;
   the page and `models.py` cite ADR 0005 and ADR 0004. Also corrected the end-to-end example,
   which showed `submitRequest(userId, communityId, …)`: `web/src/api/data.js` sets the caller
   with `setCurrentUser(userId)` and takes `submitRequest(communityId, {category, description})`.
   The diagram keeps its final-milestone scope; `docs/architecture/` (Entry 144) covers the
   production-v1 additions.
4. After the human's approval, applied `AGENT-164`; checked that no "planned" remains and that the
   SVG parses as XML; drafted Entry 147 (`AGENT-166`).
5. Before reporting, checked the draft's claims: rendered the SVG with macOS Quick Look and viewed
   it (every changed label fits its box), and found that two labels are one or two characters
   longer than before. `AGENT-166` said the SVG had not been rendered and that no label was
   longer, so the agent wrote `AGENT-167` with corrected checks and risk fields rather than edit
   `AGENT-166` (the patch rules forbid changing a patch file once written). After approval,
   applied `AGENT-167`.

## 3. Open for the team

- Sandeep Garg, who owns the architecture document, to review the result against the running
  system and update its status line ("draft prepared by Claude Code (AGENT-30) for team review").
- Delete the unused `agent-patches/AGENT-166-PROD-3a-ledger-entry-147.patch`.
- `AGENT-165` (`AGENTS.md`, 4a): apply only after a team member runs the fresh-clone check, and fill
  in its "Checked on a fresh clone by …" line.
