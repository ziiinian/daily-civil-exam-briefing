#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
RESULT_DIR="${RESULT_DIR:-$REPO_DIR/evidence}"
CODEX_BIN="${CODEX_BIN:-$(command -v codex || true)}"
MODEL="${CODEX_MODEL:-gpt-5.3-codex}"
SANDBOX="${SANDBOX:-workspace-write}"
TIMEOUT="${TIMEOUT:-240}"
TASK_NAME="search-$(date +%s)"
OUTPUT=""
PROMPT=""
GATEWAY_URL="${OPENCLAW_GATEWAY_URL:-http://127.0.0.1:18789}"
HOOK_TOKEN="${OPENCLAW_HOOK_TOKEN:-}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --prompt) PROMPT="$2"; shift 2 ;;
    --output) OUTPUT="$2"; shift 2 ;;
    --task-name) TASK_NAME="$2"; shift 2 ;;
    --timeout) TIMEOUT="$2"; shift 2 ;;
    --model) MODEL="$2"; shift 2 ;;
    *) echo "Unknown flag: $1"; exit 1 ;;
  esac
done

if [[ -z "$PROMPT" ]]; then
  echo "ERROR: --prompt is required"
  exit 1
fi
if [[ -z "$CODEX_BIN" ]]; then
  echo "ERROR: codex CLI not found in PATH"
  exit 1
fi
if [[ -z "${OPENAI_API_KEY:-}" ]]; then
  echo "ERROR: OPENAI_API_KEY is not set"
  exit 1
fi

mkdir -p "$RESULT_DIR"
if [[ -z "$OUTPUT" ]]; then
  OUTPUT="$RESULT_DIR/${TASK_NAME}.md"
fi

cat > "$OUTPUT" <<EOF
# Deep Search Report
**Query:** $PROMPT
**Status:** In progress...
---
EOF

SEARCH_INSTRUCTION="You are a research assistant. Search the web for the following query.

CRITICAL RULES:
1. Write findings to $OUTPUT INCREMENTALLY — after EACH search, append what you found immediately. Do NOT wait until the end.
2. Start the file with a title and query, then append sections as you discover them.
3. Keep searches focused — max 8 web searches. Synthesize what you have, don't over-research.
4. Include source URLs inline.
5. End with a brief summary section.

Query: $PROMPT

Start by writing the file header NOW, then search and append."

TIMEOUT_CMD=""
if command -v timeout >/dev/null 2>&1; then
  TIMEOUT_CMD="timeout"
elif command -v gtimeout >/dev/null 2>&1; then
  TIMEOUT_CMD="gtimeout"
fi

set +e
if [[ -n "$TIMEOUT_CMD" ]]; then
  "$TIMEOUT_CMD" "$TIMEOUT" "$CODEX_BIN" exec \
    --model "$MODEL" \
    --full-auto \
    --sandbox "$SANDBOX" \
    -c 'model_reasoning_effort="low"' \
    "$SEARCH_INSTRUCTION"
  EXIT_CODE=$?
else
  "$CODEX_BIN" exec \
    --model "$MODEL" \
    --full-auto \
    --sandbox "$SANDBOX" \
    -c 'model_reasoning_effort="low"' \
    "$SEARCH_INSTRUCTION"
  EXIT_CODE=$?
fi
set -e

echo -e "\n---\n_Search completed at $(date -u)_" >> "$OUTPUT"

echo "[run_codex_deep_search] exit=${EXIT_CODE} output=${OUTPUT}"

if [[ -n "$HOOK_TOKEN" ]]; then
  WAKE_TEXT="[DEEP_SEARCH_DONE] task=${TASK_NAME} output=${OUTPUT} status=$( [[ "$EXIT_CODE" == "0" ]] && echo done || echo failed )"
  HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X POST \
    "$GATEWAY_URL/hooks/wake" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${HOOK_TOKEN}" \
    -d "{\"text\":\"${WAKE_TEXT}\",\"mode\":\"now\"}" 2>/dev/null || true)
  echo "[run_codex_deep_search] wake_http=${HTTP_CODE}"
fi

exit "$EXIT_CODE"
