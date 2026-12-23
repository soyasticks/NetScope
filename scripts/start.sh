#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for f in build/netscope_monitor build/netscope_capture .venv/bin/python frontend/node_modules/.bin/vite; do
  [[ -x "$f" ]] || { echo "Missing $f; finish earlier installation steps" >&2; exit 1; }
done
[[ $(node -p process.platform) == linux ]] || { echo 'Use Linux Node.js'; exit 1; }
for port in 8000 5173 9090 9091; do
  if ss -H -lntu "sport = :$port" | grep -q .; then echo "Port $port occupied; stop previous terminals"; exit 1; fi
done
mkdir -p logs
pids=()
cleanup() {
  trap - EXIT INT TERM
  for pid in "${pids[@]}"; do kill -TERM -- "-$pid" 2>/dev/null || true; done
  wait || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
launch() { local name=$1; shift; setsid "$@" >"logs/$name.log" 2>&1 & pids+=("$!"); }
export NETSCOPE_INITIAL_SCENARIO="${1:-normal}"
launch backend .venv/bin/python -m uvicorn app:app --app-dir backend --host 127.0.0.1 --port 8000
launch monitor bash -o pipefail -c './build/netscope_monitor 1000 500 tcp 127.0.0.1 9090 udp 127.0.0.1 9091 | .venv/bin/python backend/ingest.py'
launch capture bash -o pipefail -c './build/netscope_capture lo 100000 | .venv/bin/python backend/ingest.py'
launch frontend bash -c 'cd frontend && exec node node_modules/vite/bin/vite.js --host 127.0.0.1 --port 5173 --strictPort'
echo 'Dashboard: http://localhost:5173 (allow a few seconds). Logs: logs/. Ctrl+C stops the stack.'
while true; do
  for pid in "${pids[@]}"; do kill -0 "$pid" 2>/dev/null || { echo 'A service exited; inspect logs/'; exit 1; }; done
  sleep 1
done
