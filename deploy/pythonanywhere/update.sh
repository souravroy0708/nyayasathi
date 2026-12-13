#!/usr/bin/env bash
# Deploy the latest code from GitHub to PythonAnywhere.
# Run from a PythonAnywhere Bash console:  bash deploy/pythonanywhere/update.sh [domain]
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
USERNAME="${USER:-$(whoami)}"
DOMAIN="${1:-${USERNAME}.pythonanywhere.com}"
VENV="${HOME}/.virtualenvs/${VENV_NAME:-nyayasathi}"

cd "$PROJECT_DIR"
echo "==> Pulling latest code"
git pull --ff-only

echo "==> Updating dependencies"
"$VENV/bin/pip" install -r requirements.txt --quiet

echo "==> Checking the app starts (also applies database column additions)"
"$VENV/bin/python" -c "import app.main; print('App OK')"

echo "==> Reloading $DOMAIN"
"$VENV/bin/pa" website reload --domain "$DOMAIN"
echo "==> Live at https://$DOMAIN"
