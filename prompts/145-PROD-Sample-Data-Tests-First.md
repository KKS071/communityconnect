# Prompt 145 — T2 Sample-Data View Tests First

Date: 2026-12-08. Tool: OpenAI Codex and t2_test_writer (test-writer).
Human: Gustavo Abreu.

## Human prompt (verbatim)

> Approved. Go ahead with all three T2 commits and adminer:6.3.1-standalone, run the checks, and commit the changes.

## Approved second commit

Write tests/test_sample_data_views.py from the committed view contract in docs/sample-data.md
and backend-design §1 before implementation; no application source inspection by test-writer.
Cover exact columns/types, empty/seeded rows, null units, unassigned users, greatest-history-ID
ordering and creation fallback, per-attempt payment status/amounts and Paid totals, excluded
secrets, rejected INSERT/UPDATE/DELETE and repeated initialization. Change only the metadata
query in tests/test_migrations.py to filter BASE TABLEs; preserve expected columns/assertions.
Prepare/apply unique patches, run focused tests before SQL and commit with Ledger Entry 135.
