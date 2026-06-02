#!/bin/bash
# Local dev: starts backend (8002) + frontend (5173) together.
# Usage: ./dev.sh YOUR_PASSWORD
set -e
PW=${1:-test123}
ROOT="$(cd "$(dirname "$0")" && pwd)"

cd "$ROOT/backend"
export APP_PASSWORD_HASH=$(.venv/bin/python -c "from app.auth import hash_password; print(hash_password('$PW'))")
export JWT_SECRET="dev-secret"
echo "Backend → http://localhost:8002  (password: $PW)"
.venv/bin/uvicorn app.main:app --reload --port 8002 &
BE=$!

cd "$ROOT/frontend"
echo "Frontend → http://localhost:5173"
npm run dev &
FE=$!

trap "kill $BE $FE 2>/dev/null" EXIT
wait
