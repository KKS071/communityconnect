# Prompt 125 — Design System and Mobile Layout for the Page

## Objective

Make the page mobile-friendly and accessible, with one small design system. The behaviour, the
API calls, `data.js` and every text, role and ARIA name the tests use all stay the same.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent. No subagent.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-103` (styles and components);
  - `AGENT-104` (`docs/design-system.md`, a patch for the human to apply);
  - `AGENT-105` (this prompt and Entry 115).

## 1. Human prompts and answers (verbatim)

> Let's use a design language and systemt to make this mobile friendly and available for users

> approved, go ahead with the design system

Answers to the agent's questions:
- Approach: "Own tokens + plain CSS (Recommended)".
- Look: "Calm, civic, trustworthy (Recommended)".

## 2. How the agent did it

1. **Plan first.** A bounded plan was approved before any edit.
2. **Three stylesheets:**
   - tokens, with a dark theme;
   - base: reset, focus ring, skip link, reduced motion;
   - components: header, cards, fields, buttons, alerts, badges, lists, and a table that becomes
     stacked cards under 600 px.
3. **Components changed in class names and structure only.**
   - A `Badge` component shows status.
   - The payments table cells have `data-label` for the mobile view.
   - No text, role or ARIA name the tests use was changed.
4. **Checks:**
   - the page tests, unchanged;
   - the build;
   - a contrast check of all 24 text colour pairs against WCAG AA.
