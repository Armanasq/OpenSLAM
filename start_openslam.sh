#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")"

for command in python3 npm curl setsid; do
    command -v "$command" >/dev/null || { printf 'Missing command: %s\n' "$command" >&2; exit 1; }
done

python3 - <<'PY'
import socket

for port in (8007, 3001):
    with socket.socket() as sock:
        try:
            sock.bind(("127.0.0.1", port))
        except OSError as exc:
            raise SystemExit(f"Port {port} is unavailable: {exc}. Stop the owning service explicitly.")
PY

if [[ ! -x venv/bin/python ]]; then
    python3 -m venv venv
fi
venv/bin/python -m pip install -r requirements.txt

if [[ ! -d frontend/node_modules ]]; then
    (cd frontend && npm ci)
fi

mkdir -p data uploads results cache temp logs plugins connectors
backend_pid=
frontend_pid=

cleanup() {
    local rc=$?
    trap - EXIT INT TERM
    for pid in "$frontend_pid" "$backend_pid"; do
        if [[ -n "$pid" ]]; then
            kill -TERM -- "-$pid" 2>/dev/null || true
        fi
    done
    for pid in "$frontend_pid" "$backend_pid"; do
        if [[ -n "$pid" ]]; then
            wait "$pid" 2>/dev/null || true
        fi
    done
    exit "$rc"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

wait_http() {
    local url=$1 pid=$2 logfile=$3
    for ((attempt=0; attempt<60; attempt++)); do
        kill -0 "$pid" 2>/dev/null || { printf 'Service exited: %s\n' "$logfile" >&2; return 1; }
        if curl --fail --silent --max-time 2 "$url" >/dev/null; then
            return 0
        fi
        sleep 1
    done
    printf 'Readiness check failed: %s (see %s)\n' "$url" "$logfile" >&2
    return 1
}

OPENSLAM_BACKEND_HOST=127.0.0.1 OPENSLAM_BACKEND_PORT=8007 \
    setsid venv/bin/python run_backend.py > logs/backend.log 2>&1 &
backend_pid=$!
wait_http http://127.0.0.1:8007/api/health "$backend_pid" logs/backend.log

cd frontend
HOST=127.0.0.1 PORT=3001 BROWSER=none setsid npm start > ../logs/frontend.log 2>&1 &
frontend_pid=$!
cd ..
wait_http http://127.0.0.1:3001/ "$frontend_pid" logs/frontend.log

printf 'Frontend: http://127.0.0.1:3001\nAPI: http://127.0.0.1:8007/docs\n'
printf 'Press Ctrl-C to stop the services started by this script.\n'
if wait -n "$backend_pid" "$frontend_pid"; then
    printf 'A service stopped unexpectedly.\n' >&2
    exit 1
else
    exit $?
fi
