#!/usr/bin/env bash
set -euo pipefail

# Enforce a per-PR auto-review run limit before the model is called.
#
# Required environment:
#   GH_TOKEN, GITHUB_REPOSITORY, GITHUB_RUN_ID, PR_NUMBER, HEAD_SHA
# Optional:
#   MAX_RUNS (default 3), GITHUB_SERVER_URL, GITHUB_STEP_SUMMARY
#
# The script counts previous `opencode-review.yml` runs on pull_request events
# for this PR, excluding the current run. At the limit it posts a refusal
# comment with the reason, head SHA and logs link, then exits non-zero so the
# workflow never reaches the OpenCode action.

MAX_RUNS="${MAX_RUNS:-3}"
SERVER_URL="${GITHUB_SERVER_URL:-https://github.com}"
RUN_URL="${SERVER_URL}/${GITHUB_REPOSITORY}/actions/runs/${GITHUB_RUN_ID}"
WORKFLOW_FILE="opencode-review.yml"

if ! [[ "$MAX_RUNS" =~ ^[1-9][0-9]*$ ]]; then
  echo "::error::MAX_RUNS must be a positive integer, got: $MAX_RUNS"
  exit 1
fi

if ! runs_json="$(gh api --paginate --slurp \
  "repos/${GITHUB_REPOSITORY}/actions/workflows/${WORKFLOW_FILE}/runs?event=pull_request&per_page=100")"; then
  echo "::error title=Review limit check::Failed to read previous review runs; refusing to call the model."
  exit 1
fi

count="$(printf '%s' "$runs_json" | jq --argjson pr "$PR_NUMBER" --argjson current "$GITHUB_RUN_ID" '
  [ .[].workflow_runs[]?
    | select(.id != $current)
    | select(any(.pull_requests[]?; .number == $pr))
  ] | length
')"

echo "PR #${PR_NUMBER}: previous review runs=${count}, limit=${MAX_RUNS}, head SHA=${HEAD_SHA}"

if [ "$count" -lt "$MAX_RUNS" ]; then
  exit 0
fi

message="Авторевью остановлено до вызова модели: исчерпан предел ${MAX_RUNS} запусков на PR #${PR_NUMBER}.

- Причина: у этого PR уже ${count} запусков(ов) workflow \`${WORKFLOW_FILE}\`.
- Head SHA: \`${HEAD_SHA}\`
- Логи текущего отказа: ${RUN_URL}"

echo "::error title=Review run limit::PR #${PR_NUMBER} reached ${count}/${MAX_RUNS} review runs; head SHA ${HEAD_SHA}; logs ${RUN_URL}"

if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
  {
    printf '## Авторевью остановлено\n\n'
    printf '%s\n' "$message"
  } >> "$GITHUB_STEP_SUMMARY"
fi

if [ -n "${GH_TOKEN:-}" ]; then
  gh pr comment "$PR_NUMBER" --body "$message" >/dev/null || true
fi

exit 1
