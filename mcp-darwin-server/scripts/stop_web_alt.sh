#!/usr/bin/env bash
# Stop alternative MCP web server instance
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PID_FILE="$ROOT_DIR/run/web-server-alt.pid"

if [ ! -f "$PID_FILE" ]; then
  echo "No PID file found; web server (alt) is not running."
  exit 0
fi

PID=$(cat "$PID_FILE")
if kill -0 "$PID" 2>/dev/null; then
  kill "$PID"
  echo "Stopped MCP web server (alt) (PID $PID)"
else
  echo "Process $PID not running; cleaning stale PID file."
fi

rm -f "$PID_FILE"
