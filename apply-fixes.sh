#!/usr/bin/env bash
# Run this from the ROOT of your student-task-manager project folder
# (the folder that directly contains "backend/", "nginx/", "docker-compose.yml").
#
# Usage (from WSL):
#   bash apply-fixes.sh
set -e

if [ ! -d "backend" ] || [ ! -f "docker-compose.yml" ]; then
  echo "ERROR: run this from the project root (folder containing backend/ and docker-compose.yml)."
  exit 1
fi

if [ ! -f "student-task-manager-fixes.patch" ]; then
  echo "ERROR: student-task-manager-fixes.patch must be in the same folder as this script."
  exit 1
fi

echo "==> Applying patch..."
git apply --check student-task-manager-fixes.patch
git apply student-task-manager-fixes.patch
echo "==> Patch applied successfully."

echo "==> Installing/updating Python dependencies (adds Flask-Limiter)..."
if [ -d "backend/venv" ]; then
  # shellcheck disable=SC1091
  source backend/venv/bin/activate
fi
pip install -r backend/requirements.txt --quiet

echo "==> Removing old SQLite dev database so new indexes/schema apply cleanly..."
rm -f backend/instance/app.db

echo ""
echo "All done. Fixed:"
echo "  - CSRF protection now enforced app-wide (was missing on delete/toggle)"
echo "  - debug=True removed from run.py / app.py"
echo "  - register() race condition + user-enumeration handled"
echo "  - open-redirect fix on login's 'next' param"
echo "  - SQLite indexes added on all foreign key columns"
echo "  - WAL mode + foreign_keys pragma enabled for SQLite"
echo "  - rate limiting added on /login and /register"
echo "  - category color field validated server-side"
echo "  - live AJAX search actually wired up (was dead code before)"
echo "  - Docker container now runs as non-root user"
echo "  - README corrected (port 8080, real feature claims)"
echo ""
echo "Next: cd backend && python run.py   (or docker compose up --build -d from root)"
