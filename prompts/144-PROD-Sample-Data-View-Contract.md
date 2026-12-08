# Prompt 144 — T2 Sample-Data View Contract and Guide

Date: 2026-12-08. Tool: OpenAI Codex. Human: Gustavo Abreu.

## Human prompt (verbatim)

> Approved. Go ahead with all three T2 commits and adminer:6.3.1-standalone, run the checks, and commit the changes.

## Approved first commit

Create docs/sample-data.md defining the exact three view schemas, one row per membership,
request or payment attempt; latest request history by ID, with creation-time fallback;
read-only semantics and excluded secrets. Add view definitions in backend-design §1. Explain
local setup, Adminer login and schema demo, actual demo aliases and counts, empty initial
payments, and ready-to-run inspection/Paid-only totals queries. Prepare and apply a unique
patch, check documentation and commit with Ledger Entry 134. User approved two later commits:
tests first, then SQL/master/Adminer Compose implementation and full validation.
