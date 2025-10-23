#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PID_FILE="$ROOT_DIR/run/stdio-server.pid"
LOG_FILE="$ROOT_DIR/mcp-stdio.log"
mkdir -p "$ROOT_DIR/run"
if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
  echo "MCP stdio server already running (PID $(cat "$PID_FILE"))"
  exit 0
fi
: "${DARWIN_API_BASE:=http://localhost:8091}"
: "${OLLAMA_API_BASE:=http://localhost:11434}"
nohup env DARWIN_API_BASE="$DARWIN_API_BASE" OLLAMA_API_BASE="$OLLAMA_API_BASE" \
  node "$ROOT_DIR/dist/index.js" >> "$LOG_FILE" 2>&1 &
PID=$!
echo $PID > "$PID_FILE"
echo "Started MCP stdio server (PID $PID)"
