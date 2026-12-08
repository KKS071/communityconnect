# Prompt 138 — Second-Round Decisions on the Production v1 Proposals

## Objective

Record Gustavo Abreu's answers to the five blocking decisions in
`docs/proposals/production-v1/README.md`, and resolve the AC-38 conflict note in the S-6 / NFR-3
proposal, before any of S-9, S-12, NFR-1 or NFR-2 is accepted into `docs/design/`.

## Execution

- Date: 2026-12-08.
- Tool: Claude Code, Claude Opus 5.5 (`claude-opus-5-5`), main agent.
- Human: Gustavo Abreu.
- Outputs: `AGENT-126` (the two proposal files, this prompt and Entry 128).

## 1. Human prompts (verbatim)

> 1. I agree with the default with sample prefilled account user and passwords in demo mode 2. I agree on S-9 and discussed offline with the team. agree on recommendations for 3-5 we can use mailpit for this

> Understood and agreed on the conflict earlier stated, please follow your best recommendation.

## 2. What was recorded

1. Header sign-in is the default outside production; production refuses header mode and
   `DEMO_MODE`. Demo mode offers pre-filled sample accounts, one click each.
2. S-9 (owner and tenant model) is accepted; the team discussed it offline.
3. Follow DD-9: the card fee applies to credit cards only; AC-38 is to be reworded; the legal
   check is still required; the fee stays off until it is done.
4. ACH charging sits behind `ACH_CHARGING_ENABLED`, off by default.
5. Email in development goes to Mailpit (`axllent/mailpit`, SMTP 1025, inbox on 8025) through
   the standard library's `smtplib`; no new Python dependency. The production provider is still
   to be chosen.
6. "Passwords" (item 1): following the recommendation, demo sign-in is one click with no
   password; the real sign-in stays the magic link (ADR 0008), which stores no passwords.
