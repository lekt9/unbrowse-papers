#!/usr/bin/env bash
# One live learn on one site, in a fresh node, then the same task again with the browser OFF.
# Runs inside the scratch clone /tmp/unb-measure (contingency/core-merge db3ad68). Never the demo worktree.
#   site_learn.sh <id> <url> <intent> <params-json> <outdir>
# Writes <outdir>/{node-learn.log,learn.json,learn.err,node-replay.log,replay.json,replay.err,timing.env}
set -uo pipefail
ID="$1" URL="$2" INTENT="$3" PARAMS="$4" OUT="$5"
REPO=/tmp/unb-measure
cd "$REPO" || exit 3
mkdir -p "$OUT"
PORT=6991 KURI_PORT=7811        # demo uses 6979/7790; keep clear of it
BASE="http://127.0.0.1:$PORT"

# Same node mode as scripts/contingency-demo.sh. No model keys: every chat call in src/ is gated on these.
unset UNBROWSE_BACKEND_URL UNBROWSE_API_KEY UNBROWSE_LOCAL_ONLY UNBROWSE_REGISTRY_LOOKUP OPENAI_API_KEY NEBIUS_API_KEY
export UNBROWSE_CONFIG_DIR="$OUT/config" TRACES_DIR="$OUT/traces"
export UNBROWSE_VAULT_BACKEND=file UNBROWSE_BROWSER_COOKIE_IMPORT=0
export UNBROWSE_NON_INTERACTIVE=1 UNBROWSE_TOS_ACCEPTED=1
export UNBROWSE_KURI_PORT="$KURI_PORT" KURI_NO_TELEMETRY=1 PORT UNBROWSE_URL="$BASE"

now_ms() { date +%s%3N; }
NODE_PID=""
stop_node() {
  [ -n "$NODE_PID" ] || return 0
  kill -TERM -- "-$NODE_PID" 2>/dev/null
  for _ in $(seq 1 40); do kill -0 "$NODE_PID" 2>/dev/null || break; sleep 0.25; done
  kill -KILL -- "-$NODE_PID" 2>/dev/null
  NODE_PID=""
}
trap stop_node EXIT
start_node() {
  setsid bun src/index.ts >"$1" 2>&1 &
  NODE_PID=$!
  for _ in $(seq 1 90); do
    curl -fsS -m 1 "$BASE/health" >/dev/null 2>&1 && return 0
    kill -0 "$NODE_PID" 2>/dev/null || return 1
    sleep 0.5
  done
  return 1
}

T0=$(now_ms)
start_node "$OUT/node-learn.log" || { echo "NODE_UP=0" >"$OUT/timing.env"; exit 4; }
T1=$(now_ms)
timeout 300 bun src/cli.ts resolve --intent "$INTENT" --url "$URL" --params "$PARAMS" --force-capture --no-auto-start \
  >"$OUT/learn.json" 2>"$OUT/learn.err"
LEARN_RC=$?
T2=$(now_ms)
stop_node
T3=$(now_ms)
UNBROWSE_BROWSER=off start_node "$OUT/node-replay.log" || true
T4=$(now_ms)
timeout 120 bun src/cli.ts resolve --intent "$INTENT" --url "$URL" --params "$PARAMS" --no-auto-start \
  >"$OUT/replay.json" 2>"$OUT/replay.err"
REPLAY_RC=$?
T5=$(now_ms)
stop_node
cat >"$OUT/timing.env" <<EOT
NODE_UP=1
NODE_START_MS=$((T1-T0))
LEARN_MS=$((T2-T1))
LEARN_RC=$LEARN_RC
REPLAY_NODE_START_MS=$((T4-T3))
REPLAY_MS=$((T5-T4))
REPLAY_RC=$REPLAY_RC
EOT
