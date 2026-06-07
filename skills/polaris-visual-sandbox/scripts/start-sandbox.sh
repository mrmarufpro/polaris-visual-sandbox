#!/usr/bin/env bash
# Start the Polaris visual sandbox and print connection info as JSON.
#
# The sandbox runs from a stable cache dir (NOT inside any project). It renders
# the CURRENT project's exact @shopify/polaris + React by discovering that
# project's node_modules and aliasing Vite to it — so the rendered DOM matches
# what the project ships. The plugin owns the build tooling (vite + swc); the
# project owns the components and styles.
#
# Usage:
#   start-sandbox.sh [--project-dir <path>] [--node-modules <path>]
#                    [--port <n>] [--host <h>] [--reset] [--foreground]
#
#   --project-dir <path>   Project to render Polaris from (default: $PWD).
#   --node-modules <path>  Skip discovery; use this node_modules directly.
#   --port <n>             Dev server port (default: 6090).
#   --host <h>             Bind/display host (default: localhost).
#   --reset                Reset Slot.tsx to the placeholder before starting.
#   --foreground           Run in the foreground (for process-reaping shells).
#
# On success prints one JSON line:
#   {"type":"sandbox-started","url":...,"port":...,"slot_path":...,
#    "run_dir":...,"node_modules":...,"polaris_styles":...,"polaris_version":...}

set -u

err() { printf '{"type":"error","error":%s}\n' "$(json_str "$1")"; exit 1; }
json_str() { python3 -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$1" 2>/dev/null || printf '"%s"' "$1"; }

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Plugin root: prefer the env Claude Code sets, else derive (scripts/ -> skill -> skills -> plugin root).
PLUGIN_ROOT="${CLAUDE_PLUGIN_ROOT:-$(cd "$SCRIPT_DIR/../../.." && pwd)}"
SANDBOX_SRC="$PLUGIN_ROOT/sandbox"
[ -f "$SANDBOX_SRC/vite.config.ts" ] || err "sandbox source not found at $SANDBOX_SRC (CLAUDE_PLUGIN_ROOT=${CLAUDE_PLUGIN_ROOT:-unset})"

# Args
PROJECT_DIR="$PWD"
NODE_MODULES=""
PORT="${SANDBOX_PORT:-6090}"
HOST="${SANDBOX_HOST:-localhost}"
RESET="false"
FOREGROUND="false"
while [ $# -gt 0 ]; do
  case "$1" in
    --project-dir) PROJECT_DIR="$2"; shift 2;;
    --node-modules) NODE_MODULES="$2"; shift 2;;
    --port) PORT="$2"; shift 2;;
    --host) HOST="$2"; shift 2;;
    --reset) RESET="true"; shift;;
    --foreground|--no-daemon) FOREGROUND="true"; shift;;
    *) err "unknown argument: $1";;
  esac
done

command -v node >/dev/null 2>&1 || err "node is required but not found on PATH"
command -v npm  >/dev/null 2>&1 || err "npm is required but not found on PATH"

PROJECT_DIR="$(cd "$PROJECT_DIR" 2>/dev/null && pwd)" || err "project dir does not exist"

# Discover the project's node_modules that contains @shopify/polaris.
find_project_nm() {
  local cur="$1" sub nm parent
  local subdirs=("" "web/frontend" "frontend" "app" "client" "src")
  for _ in 1 2 3 4 5 6; do
    for sub in "${subdirs[@]}"; do
      nm="$cur${sub:+/$sub}/node_modules"
      if [ -e "$nm/@shopify/polaris/package.json" ]; then
        (cd "$nm" && pwd); return 0
      fi
    done
    parent="$(dirname "$cur")"; [ "$parent" = "$cur" ] && break; cur="$parent"
  done
  return 1
}

if [ -n "$NODE_MODULES" ]; then
  [ -e "$NODE_MODULES/@shopify/polaris/package.json" ] || err "no @shopify/polaris under --node-modules: $NODE_MODULES"
  NODE_MODULES="$(cd "$NODE_MODULES" && pwd)"
else
  NODE_MODULES="$(find_project_nm "$PROJECT_DIR")" || err "could not find @shopify/polaris in $PROJECT_DIR (or parents). Pass --node-modules <path>."
fi

POLARIS_STYLES="$NODE_MODULES/@shopify/polaris/build/esm/styles.css"
POLARIS_VERSION="$(node -p "require('$NODE_MODULES/@shopify/polaris/package.json').version" 2>/dev/null || echo unknown)"

# Stable run dir, outside any project and surviving plugin updates.
RUN_DIR="${POLARIS_SANDBOX_HOME:-${XDG_CACHE_HOME:-$HOME/.cache}/polaris-visual-sandbox}"
STATE_DIR="$RUN_DIR/.state"
PID_FILE="$STATE_DIR/server.pid"
LOG_FILE="$STATE_DIR/server.log"
INFO_FILE="$STATE_DIR/server-info"
mkdir -p "$RUN_DIR" "$STATE_DIR"

# Idempotent: if the port already answers, assume our server is up — re-emit info.
if curl -sf -o /dev/null "http://$HOST:$PORT" 2>/dev/null; then
  if [ -f "$INFO_FILE" ]; then cat "$INFO_FILE"; else
    printf '{"type":"sandbox-started","reused":true,"url":"http://%s:%s","port":%s,"slot_path":%s}\n' \
      "$HOST" "$PORT" "$PORT" "$(json_str "$RUN_DIR/Slot.tsx")"
  fi
  exit 0
fi

# Sync harness files (always — so plugin updates propagate). Keep Slot.tsx unless missing/--reset.
for f in index.html main.tsx SandboxProvider.tsx vite.config.ts package.json tsconfig.json; do
  cp -f "$SANDBOX_SRC/$f" "$RUN_DIR/$f"
done
cp -f "$SANDBOX_SRC/Slot.tsx" "$RUN_DIR/Slot.placeholder.tsx"
if [ "$RESET" = "true" ] || [ ! -f "$RUN_DIR/Slot.tsx" ]; then
  cp -f "$SANDBOX_SRC/Slot.tsx" "$RUN_DIR/Slot.tsx"
fi

# Install build tooling only when missing or package.json changed.
TOOLING_HASH="$(md5 -q "$RUN_DIR/package.json" 2>/dev/null || md5sum "$RUN_DIR/package.json" 2>/dev/null | awk '{print $1}')"
NEED_INSTALL="false"
[ -x "$RUN_DIR/node_modules/.bin/vite" ] || NEED_INSTALL="true"
[ "$(cat "$STATE_DIR/tooling-hash" 2>/dev/null)" = "$TOOLING_HASH" ] || NEED_INSTALL="true"
if [ "$NEED_INSTALL" = "true" ]; then
  ( cd "$RUN_DIR" && npm install --no-audit --no-fund --loglevel=error ) >"$STATE_DIR/install.log" 2>&1 \
    || err "npm install of sandbox build tooling failed — see $STATE_DIR/install.log"
  printf '%s' "$TOOLING_HASH" > "$STATE_DIR/tooling-hash"
fi

VITE_BIN="$RUN_DIR/node_modules/.bin/vite"
[ -x "$VITE_BIN" ] || err "vite not found after install at $VITE_BIN"

launch() {
  env SANDBOX_PROJECT_NM="$NODE_MODULES" SANDBOX_PORT="$PORT" SANDBOX_HOST="$HOST" \
    "$VITE_BIN" --config "$RUN_DIR/vite.config.ts"
}

write_info() {
  cat > "$INFO_FILE" <<JSON
{"type":"sandbox-started","url":"http://$HOST:$PORT","port":$PORT,"slot_path":$(json_str "$RUN_DIR/Slot.tsx"),"run_dir":$(json_str "$RUN_DIR"),"node_modules":$(json_str "$NODE_MODULES"),"polaris_styles":$(json_str "$POLARIS_STYLES"),"polaris_version":$(json_str "$POLARIS_VERSION")}
JSON
}

# Foreground mode for shells that reap detached processes.
case "${OSTYPE:-}" in msys*|cygwin*|mingw*) FOREGROUND="true";; esac
[ -n "${MSYSTEM:-}" ] && FOREGROUND="true"
[ -n "${CODEX_CI:-}" ] && FOREGROUND="true"

if [ "$FOREGROUND" = "true" ]; then
  write_info
  echo "$$" > "$PID_FILE"
  launch
  exit $?
fi

nohup bash -c 'env SANDBOX_PROJECT_NM="$0" SANDBOX_PORT="$1" SANDBOX_HOST="$2" "$3" --config "$4"' \
  "$NODE_MODULES" "$PORT" "$HOST" "$VITE_BIN" "$RUN_DIR/vite.config.ts" >"$LOG_FILE" 2>&1 &
SERVER_PID=$!
disown "$SERVER_PID" 2>/dev/null
echo "$SERVER_PID" > "$PID_FILE"

# Wait for the port to answer.
for _ in $(seq 1 120); do
  if curl -sf -o /dev/null "http://$HOST:$PORT" 2>/dev/null; then
    write_info
    cat "$INFO_FILE"
    exit 0
  fi
  if ! kill -0 "$SERVER_PID" 2>/dev/null; then
    err "sandbox server exited during startup — see $LOG_FILE"
  fi
  sleep 0.5
done
err "sandbox did not become ready on http://$HOST:$PORT within 60s — see $LOG_FILE"
