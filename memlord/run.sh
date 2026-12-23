#!/bin/bash
# Starts Memlord, which stores its data in an external PostgreSQL database.
set -euo pipefail

DATA=/data
MEMLORD_PID=""
HELPER_PID=""

log() { echo "[memlord-app] $*"; }
option() {
    python3 -c 'import json,sys
v = json.load(open("/data/options.json")).get(sys.argv[1])
print(str(v).lower() if isinstance(v, bool) else v or "")' "$1"
}

cleanup() {
    local status=$?
    trap - EXIT TERM INT
    log "Stopping"
    for pid in $HELPER_PID $MEMLORD_PID; do
        kill "$pid" 2>/dev/null || true
        for _ in $(seq 20); do kill -0 "$pid" 2>/dev/null || break; sleep 0.5; done
        kill -9 "$pid" 2>/dev/null || true
    done
    exit "$status"
}
trap cleanup EXIT
trap 'exit 0' TERM INT

# --- Memlord ----------------------------------------------------------------
DB_URL=$(option database_url)
if [ -z "$DB_URL" ]; then
    log "database_url is not set. Set it to postgresql+asyncpg://USER:PASSWORD@HOST:5432/memory"
    exit 1
fi

# After a reboot or a backup, the database can start later than this app.
log "Waiting for the database"
DB_URL="$DB_URL" python3 - <<'PY'
import os, socket, sys, time
from urllib.parse import urlsplit

url = urlsplit(os.environ["DB_URL"])
if not url.hostname:
    sys.exit("[memlord-app] database_url has no host name")
address = (url.hostname, url.port or 5432)
deadline = time.monotonic() + 300
while True:
    try:
        socket.create_connection(address, timeout=5).close()
        break
    except OSError as error:
        if time.monotonic() > deadline:
            sys.exit(f"[memlord-app] Cannot reach the database at {address[0]}:{address[1]}: {error}")
        time.sleep(3)
PY

if [ ! -s "$DATA/jwt_secret" ]; then
    (umask 077; python3 -c 'import secrets; print(secrets.token_urlsafe(48))' > "$DATA/jwt_secret")
fi
install -d -o memlord -g memlord "$DATA/onnx"

MEMLORD_BASE_URL=$(option base_url)
MEMLORD_ALLOW_REGISTRATION=$(option allow_registration)
MEMLORD_OAUTH_JWT_SECRET=$(cat "$DATA/jwt_secret")
export MEMLORD_BASE_URL MEMLORD_ALLOW_REGISTRATION MEMLORD_OAUTH_JWT_SECRET
export MEMLORD_DB_URL="$DB_URL"
export MEMLORD_MODEL_DIR=$DATA/onnx MEMLORD_HOST=0.0.0.0 MEMLORD_PORT=8000

if [ ! -s "$DATA/onnx/model.onnx" ]; then
    log "Downloading the embedding model (first start only, this can take several minutes)"
fi
cd /app
export HOME=/tmp
setpriv --reuid=memlord --regid=memlord --clear-groups /docker-entrypoint.sh python /start.py &
MEMLORD_PID=$!

python3 /ha_clients.py &
HELPER_PID=$!

wait "$MEMLORD_PID"
