#!/usr/bin/env bash
# Headless reviewer run for one finished backend task (final milestone, handout 4d).
# Usage: scripts/review_task.sh <base-commit> <head-commit> <label>
# Writes evidence/final/reviewer-<label>.json, the raw output of the reviewer subagent.
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

if [[ $# -ne 3 ]]; then
    echo "usage: $0 <base-commit> <head-commit> <label>" >&2
    exit 2
fi
BASE=$1
HEAD_REF=$2
LABEL=$3

FILES=$(git diff --name-only "$BASE" "$HEAD_REF" -- app/)
if [[ -z "$FILES" ]]; then
    echo "No changed application files between $BASE and $HEAD_REF." >&2
    exit 1
fi

mkdir -p evidence/final
OUT="evidence/final/reviewer-${LABEL}.json"

PROMPT="Use the reviewer subagent to review these files, changed between $BASE and $HEAD_REF,
against docs/backend-design.md (the API contract, the INV rules and the check order), the
story design docs docs/design/S-1.md and docs/design/S-6.md, and the acceptance criteria in
docs/requirements/backlog.md.

Read AGENTS.md first.
Put the INV ID or AC ID a finding affects in ac_id, or \"none\".
Do not edit any files.
Report only what the reviewer finds.
Return the verdict and findings using the supplied JSON schema.

Files:
$FILES"

claude -p "$PROMPT" \
    --output-format json \
    --json-schema "$(cat agent/review-schema.json)" \
    > "$OUT"

echo "Wrote $OUT"
