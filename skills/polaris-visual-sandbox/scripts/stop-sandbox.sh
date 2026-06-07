#!/usr/bin/env bash
# Stop the Polaris visual sandbox and (optionally) reset the slot.
#
# Usage:
#   stop-sandbox.sh [--reset] [--port <n>]
#
#   --reset      Restore Slot.tsx to the placeholder after stopping.
#   --port <n>   Port the server is on (default: 6090) — used only for messaging.

set -u

RUN_DIR="${POLARIS_SANDBOX_HOME:-${XDG_CACHE_HOME:-$HOME/.cache}/polaris-visual-sandbox}"
STATE_DIR="$RUN_DIR/.state"
PID_FILE="$STATE_DIR/server.pid"
RESET="false"
PORT="6090"
while [ $# -gt 0 ]; do
  case "$1" in
    --reset) RESET="true"; shift;;
    --port) PORT="$2"; shift 2;;
    *) shift;;
  esac
done

if [ -f "$PID_FILE" ]; then
  PID="$(cat "$PID_FILE" 2>/dev/null)"
  if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then
    kill "$PID" 2>/dev/null
    # vite may spawn children; best-effort sweep of the process group.
    pkill -P "$PID" 2>/dev/null
  fi
  rm -f "$PID_FILE"
fi
rm -f "$STATE_DIR/server-info"

if [ "$RESET" = "true" ] && [ -f "$RUN_DIR/Slot.placeholder.tsx" ]; then
  cp -f "$RUN_DIR/Slot.placeholder.tsx" "$RUN_DIR/Slot.tsx"
fi

echo '{"type":"sandbox-stopped"}'
