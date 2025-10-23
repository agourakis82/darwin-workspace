#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PID_FILE="$ROOT_DIR/run/web-server.pid"
if [ ! -f "$PID_FILE" ]; then
  echo "No PID file found; web server is not running."
  exit 0
fi
PID=$(cat "$PID_FILE")
if kill -0 "$PID" 2>/dev/null; then
  kill "$PID"
  echo "Stopped MCP web server (PID $PID)"
else
  echo "Process $PID not running; cleaning stale PID file."
fi
rm -f "$PID_FILE"
