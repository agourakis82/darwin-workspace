#!/usr/bin/env bash
# Follow the MCP web server log with timestamps for quick inspection.
LOG_FILE="$(dirname "$0")/../mcp-web.log"
if [ ! -f "$LOG_FILE" ]; then
  echo "Log file not found at $LOG_FILE" >&2
  exit 1
fi
exec tail -f "$LOG_FILE"
