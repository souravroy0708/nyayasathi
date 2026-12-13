#!/usr/bin/env bash
# Add or replace one setting in .env without showing secrets, then reload the site.
# Usage (PythonAnywhere Bash console, from ~/nyayasathi):
#   bash deploy/pythonanywhere/set_key.sh GROQ_API_KEY
#   bash deploy/pythonanywhere/set_key.sh GEMINI_API_KEY
# Optional second argument: your domain (default USERNAME.pythonanywhere.com).
set -euo pipefail

NAME="${1:-}"
case "$NAME" in
  GROQ_API_KEY|GEMINI_API_KEY|ANTHROPIC_API_KEY|SECRET_KEY|AI_PROVIDER|AI_FALLBACK_ENABLED|GROQ_MODEL|GEMINI_MODEL) ;;
  *) echo "Usage: bash deploy/pythonanywhere/set_key.sh GROQ_API_KEY|GEMINI_API_KEY|ANTHROPIC_API_KEY|..." >&2; exit 1 ;;
esac

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENV_FILE="$PROJECT_DIR/.env"
USERNAME="${USER:-$(whoami)}"
DOMAIN="${2:-${USERNAME}.pythonanywhere.com}"
VENV="${HOME}/.virtualenvs/${VENV_NAME:-nyayasathi}"

[ -f "$ENV_FILE" ] || { echo "No .env found at $ENV_FILE. Run setup.sh first." >&2; exit 1; }

printf '%s (input hidden): ' "$NAME"
read -rs VALUE || VALUE=""
echo
[ -n "$VALUE" ] || { echo "Nothing entered; .env unchanged."; exit 0; }
case "$VALUE" in *$'\n'*|*'"'*) echo "Value contains a newline or quote; not saved." >&2; exit 1 ;; esac

TMP="$(mktemp "$ENV_FILE.XXXXXX")"
grep -v "^${NAME}=" "$ENV_FILE" > "$TMP" || true
printf '%s=%s\n' "$NAME" "$VALUE" >> "$TMP"
chmod 600 "$TMP"
mv "$TMP" "$ENV_FILE"
echo "Saved $NAME in .env"

if [ -x "$VENV/bin/python" ]; then
  (cd "$PROJECT_DIR" && "$VENV/bin/python" -c "import app.main" >/dev/null) && echo "App OK"
fi
if [ -x "$VENV/bin/pa" ]; then
  "$VENV/bin/pa" website reload --domain "$DOMAIN" && echo "Reloaded https://$DOMAIN"
else
  echo "Reload the site from the PythonAnywhere Web tab."
fi
echo "Check: https://$DOMAIN/healthz"
