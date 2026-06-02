#!/bin/bash
# Deploy frontend + backend to the server.
# Usage: ./deploy.sh [server_ip]
# Prereqs on server (one-time): see docs/deploy/README.md
set -e
SERVER=${1:-121.43.194.213}

echo "=== Building frontend ==="
cd "$(dirname "$0")/frontend"
npm run build

echo "=== Deploying frontend → /opt/mindmap/dist/ ==="
rsync -avz --delete dist/ root@"$SERVER":/opt/mindmap/dist/

echo "=== Deploying backend → /opt/mindmap-backend/ ==="
cd ../backend
rsync -avz \
  --exclude='.venv' --exclude='__pycache__' --exclude='*.pyc' \
  --exclude='.env' --exclude='*.db' --exclude='tests' \
  --exclude='.pytest_cache' \
  ./ root@"$SERVER":/opt/mindmap-backend/

echo "=== Installing backend deps + restarting service ==="
ssh root@"$SERVER" '
  cd /opt/mindmap-backend &&
  (test -d .venv || python3 -m venv .venv) &&
  .venv/bin/pip install -q -r requirements.txt &&
  systemctl restart mindmap &&
  systemctl --no-pager status mindmap | head -5
'

echo "=== Done ==="
