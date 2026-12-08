# Prompt 126 — Native Form Controls on the Page

## Objective

Use the browser's common form controls, so phones and desktops get real pickers:
- a calendar for the run date;
- month pickers for the billing month and the payment-history month;
- a 1–28 day list;
- a number keypad for the request id.

No new dependency.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`):
  - the main agent changed the controls;
  - the `test-writer` subagent updated the page tests.
- Human: Gustavo Abreu.
- Outputs:
  - `AGENT-106` (controls);
  - `AGENT-107` (page tests);
  - `AGENT-108` (this prompt and Entry 116).

## 1. Human prompts (verbatim)

> Let's use some of the common form controls like calendar lookups, etc.

> let's finish the product

The agent's question about the browser and the choice of controls was declined ("The user doesn't
want to proceed with this tool use"). The human then said "let's finish the product". The agent
went ahead with the option it had marked as recommended: native controls, without quick-pick
buttons.

## 2. How the agent did it

1. **The controls.**
   - `type="date"` for the run date and `type="month"` for both months.
   - A `<select>` of `1`..`28` for the day (S-6 D1).
   - `type="number"` for the request id.
2. **Tests broke as expected.** 20 page tests failed: they found fields by the `textbox` role,
   or typed values the new controls do not accept.
3. **`test-writer` updated them.**
   - Fields are now found by their label.
   - No expected value or visible text changed.
   - Three cases can no longer be entered through the page, so each was replaced by a test of
     what the page now guarantees. Each replacement names where the server rule is still tested:
     - **Day 29:** the Day list offers exactly 1 to 28.
     - **"5 December" as a run date:** the field is a date control; left empty, the run is sent
       without `today`.
     - **Month `2026-13`:** an empty month still gets the server's "Invalid month" or "Invalid
       billing month", and the field is a month control.
4. **Checks.** The page tests, coverage and the build.
