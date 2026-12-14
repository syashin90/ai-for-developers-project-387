#!/usr/bin/env bash
set -euo pipefail

# Local/CI regression test for scripts/check-pr-run-limit.sh.
# It mocks `gh` and verifies:
#   1. under the limit -> exit 0, no refusal comment;
#   2. at/over the limit -> exit 1, refusal contains reason, head SHA and logs URL.

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CHECK="$ROOT/scripts/check-pr-run-limit.sh"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

mkdir -p "$TMP/bin"
cat > "$TMP/bin/gh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
if [ "$1" = "api" ]; then
  cat "$FAKE_GH_FIXTURE"
  exit 0
fi
if [ "$1" = "pr" ] && [ "$2" = "comment" ]; then
  # gh pr comment <number> --body <body>
  shift 4
  printf '%s\n' "$1" > "$FAKE_GH_COMMENT_FILE"
  exit 0
fi
echo "unexpected gh invocation: $*" >&2
exit 1
EOF
chmod +x "$TMP/bin/gh"

write_fixture() {
  local runs="$1"
  cat > "$TMP/runs.json" <<EOF
[
  {
    "total_count": ${runs},
    "workflow_runs": [
$(for i in $(seq 1 "$runs"); do
  cat <<RUN
      {
        "id": $((100 + i)),
        "pull_requests": [{"number": 42}]
      }$([ "$i" -lt "$runs" ] && echo "," || true)
RUN
done)
    ]
  }
]
EOF
}

run_check() {
  FAKE_GH_FIXTURE="$TMP/runs.json" \
  FAKE_GH_COMMENT_FILE="$TMP/comment.txt" \
  PATH="$TMP/bin:$PATH" \
  GH_TOKEN="test-token" \
  GITHUB_REPOSITORY="syashin90/ai-for-developers-project-387" \
  GITHUB_RUN_ID="999" \
  GITHUB_SERVER_URL="https://github.com" \
  GITHUB_STEP_SUMMARY="$TMP/summary.md" \
  PR_NUMBER="42" \
  HEAD_SHA="deadbeefdeadbeefdeadbeefdeadbeefdeadbeef" \
  MAX_RUNS="3" \
  bash "$CHECK"
}

# Under limit: 2 previous runs, limit 3 -> allowed.
rm -f "$TMP/comment.txt" "$TMP/summary.md"
write_fixture 2
run_check
if [ -e "$TMP/comment.txt" ]; then
  echo "FAIL: under-limit run must not post a refusal comment" >&2
  exit 1
fi
echo "PASS: under limit exits 0"

# At limit: 3 previous runs, limit 3 -> refused before the model call.
rm -f "$TMP/comment.txt" "$TMP/summary.md"
write_fixture 3
set +e
run_check
status=$?
set -e
if [ "$status" -ne 1 ]; then
  echo "FAIL: limit run must exit 1, got $status" >&2
  exit 1
fi
for needle in "исчерпан предел 3" "Head SHA: \`deadbeefdeadbeefdeadbeefdeadbeefdeadbeef\`" "actions/runs/999" "Причина:"; do
  if ! grep -Fq "$needle" "$TMP/comment.txt"; then
    echo "FAIL: refusal comment is missing: $needle" >&2
    cat "$TMP/comment.txt" >&2
    exit 1
  fi
done
if ! grep -Fq "Авторевью остановлено" "$TMP/summary.md"; then
  echo "FAIL: step summary is missing refusal" >&2
  exit 1
fi
echo "PASS: limit refusal includes reason, head SHA and logs URL"
