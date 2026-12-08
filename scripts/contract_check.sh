#!/usr/bin/env bash
# Headless contract check (final milestone, handout 5c): the page and the backend against
# docs/backend-design.md. Writes evidence/final/contract-check.md, the raw output of the
# contract-checker subagent.
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

if [[ ! -f web/src/api/data.js ]]; then
    echo "web/src/api/data.js not found: connect the page before the contract check." >&2
    exit 1
fi

mkdir -p evidence/final
OUT=evidence/final/contract-check.md
COMMIT=$(git rev-parse --short HEAD)

PROMPT="Use the contract-checker subagent to compare the page (web/src/api/data.js and its
callers under web/src/) and the backend (app/main.py, app/models.py, and docs/openapi.json if it
exists) against the API contract in docs/backend-design.md.

Read AGENTS.md first.
Do not edit any files.
Report only what the contract-checker finds, as Markdown: a first line naming the checked
commit $COMMIT, then one numbered finding per difference with every field the subagent defines,
then the verdict."

claude -p "$PROMPT" --output-format text > "$OUT"

echo "Wrote $OUT"
