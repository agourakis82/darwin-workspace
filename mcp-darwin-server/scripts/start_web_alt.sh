#!/usr/bin/env bash
# Start alternative MCP web server instance on port 3335
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PID_FILE="$ROOT_DIR/run/web-server-alt.pid"
LOG_FILE="$ROOT_DIR/mcp-web-alt.log"

mkdir -p "$ROOT_DIR/run"

if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
  echo "MCP web server (alt) already running (PID $(cat "$PID_FILE"))"
  exit 0
fi

: "${HOST:=127.0.0.1}"
: "${PORT:=3335}"
: "${PUBLIC_BASE_URL:=http://localhost:${PORT}}"
: "${DARWIN_API_BASE:=http://localhost:8091}"
: "${OLLAMA_API_BASE:=http://localhost:11434}"

nohup env HOST="$HOST" PORT="$PORT" PUBLIC_BASE_URL="$PUBLIC_BASE_URL" \
  DARWIN_API_BASE="$DARWIN_API_BASE" OLLAMA_API_BASE="$OLLAMA_API_BASE" \
  node "$ROOT_DIR/dist/web-server.js" >> "$LOG_FILE" 2>&1 &

PID=$!
echo $PID > "$PID_FILE"
echo "Started MCP web server (alt) on $HOST:$PORT (PID $PID)"
