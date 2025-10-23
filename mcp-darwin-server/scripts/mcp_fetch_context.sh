#!/usr/bin/env bash
# Fetch recent MCP memories matching a query (default: "context") and pretty-print the result.
set -euo pipefail
QUERY="${1:-context}"
TMP_PAYLOAD=$(mktemp)
python3 - "$QUERY" <<'PY' >"$TMP_PAYLOAD"
import json
import sys
query = sys.argv[1].strip()
if not query:
    query = "context"
json.dump({"query": query, "top_k": 5}, sys.stdout)
PY
if command -v curl >/dev/null 2>&1; then
  RESPONSE=$(curl -s -X POST "http://127.0.0.1:3334/execute/darwin_search_memory" \
    -H 'Content-Type: application/json' \
    --data-binary @"$TMP_PAYLOAD")
  rm -f "$TMP_PAYLOAD"
  python3 -m json.tool <<< "$RESPONSE" 2>/dev/null || echo "$RESPONSE"
else
  echo "curl not found; cannot contact MCP web server" >&2
  rm -f "$TMP_PAYLOAD"
  exit 1
fi
