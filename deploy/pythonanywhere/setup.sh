#!/usr/bin/env bash
# One-time setup of NyayaSathi on PythonAnywhere (ASGI sites, beta).
# Run from a PythonAnywhere Bash console, inside the cloned repository:
#
#     bash deploy/pythonanywhere/setup.sh                       # US site: <username>.pythonanywhere.com
#     bash deploy/pythonanywhere/setup.sh <username>.eu.pythonanywhere.com   # EU site
#
# Before running: create an API token on the PythonAnywhere "Account" page (API Token tab).
# Safe to run again: it keeps an existing .env and reloads the site if it already exists.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
USERNAME="${USER:-$(whoami)}"
DOMAIN="${1:-${USERNAME}.pythonanywhere.com}"
VENV_NAME="${VENV_NAME:-nyayasathi}"
VENV="${HOME}/.virtualenvs/${VENV_NAME}"

say() { printf '\n\033[1;33m==> %s\033[0m\n' "$*"; }

if [ -z "${API_TOKEN:-}" ]; then
  echo "No PythonAnywhere API token found in this console."
  echo "1. Open the Account page > API Token tab > 'Create a new API token'."
  echo "2. Close this console, open a NEW Bash console (it picks up the token), and run this script again."
  exit 1
fi

# 1. Pick a Python (3.11+ needed; PythonAnywhere provides several versions)
PY="${PYTHON:-}"
if [ -z "$PY" ]; then
  for candidate in python3.13 python3.12 python3.11; do
    if command -v "$candidate" >/dev/null 2>&1; then PY="$candidate"; break; fi
  done
fi
[ -n "$PY" ] || { echo "Python 3.11+ not found. Run with PYTHON=python3.x"; exit 1; }
say "Using $PY, project at $PROJECT_DIR, domain $DOMAIN"

# 2. Virtual environment and dependencies
if [ ! -x "$VENV/bin/python" ]; then
  say "Creating virtualenv $VENV"
  "$PY" -m venv "$VENV"
fi
say "Installing dependencies (a few minutes the first time)"
"$VENV/bin/pip" install --upgrade pip >/dev/null
"$VENV/bin/pip" install -r "$PROJECT_DIR/requirements.txt"
"$VENV/bin/pip" install --upgrade pythonanywhere

# 3. Configuration (.env is never committed to Git)
ENV_FILE="$PROJECT_DIR/.env"
if [ ! -f "$ENV_FILE" ]; then
  say "Creating $ENV_FILE"
  SECRET="$("$VENV/bin/python" -c 'import secrets; print(secrets.token_urlsafe(48))')"
  echo "AI provider: paste ONE key. Gemini has a free tier (https://aistudio.google.com/apikey);"
  echo "Anthropic Claude needs paid credit. Input is hidden; press Enter to skip."
  printf 'Gemini API key (free tier): '
  read -rs GEMINI_KEY || GEMINI_KEY=""
  echo
  API_KEY=""
  printf 'Groq API key, free backup when Gemini hits its limit (https://console.groq.com/keys; Enter to skip): '
  read -rs GROQ_KEY || GROQ_KEY=""
  echo
  if [ -z "$GEMINI_KEY" ] && [ -z "$GROQ_KEY" ]; then
    printf 'Anthropic API key (leave empty for demo mode): '
    read -rs API_KEY || API_KEY=""
    echo
  fi
  cat > "$ENV_FILE" <<EOF
AI_PROVIDER=auto
GEMINI_API_KEY=${GEMINI_KEY}
GEMINI_MODEL=gemini-flash-latest
GEMINI_CHAT_MODEL=gemini-flash-latest
GROQ_API_KEY=${GROQ_KEY}
GROQ_MODEL=openai/gpt-oss-120b
AI_FALLBACK_ENABLED=true
ANTHROPIC_API_KEY=${API_KEY}
ANALYSIS_MODEL=claude-opus-5-5
CHAT_MODEL=claude-sonnet-5-5
WEB_SEARCH_ENABLED=true
WEB_SEARCH_MAX_USES=8
SECRET_KEY=${SECRET}
ENVIRONMENT=production
COOKIE_SECURE=true
ANALYSIS_BACKGROUND=true
SQLITE_WAL=false
MAX_UPLOAD_MB=15
EOF
  chmod 600 "$ENV_FILE"
else
  say "Keeping existing $ENV_FILE"
fi
mkdir -p "$PROJECT_DIR/data/uploads"

# 4. Check the app imports and the database initialises
say "Checking the app starts"
( cd "$PROJECT_DIR" && "$VENV/bin/python" -c "import app.main; print('App OK')" )

# 5. Create or reload the ASGI website
CMD="${VENV}/bin/uvicorn --app-dir ${PROJECT_DIR} --uds \${DOMAIN_SOCKET} --proxy-headers --forwarded-allow-ips='*' app.main:app"
if "$VENV/bin/pa" website get --domain "$DOMAIN" >/dev/null 2>&1; then
  say "Website exists; reloading"
  "$VENV/bin/pa" website reload --domain "$DOMAIN"
else
  say "Creating website $DOMAIN"
  "$VENV/bin/pa" website create --domain "$DOMAIN" --command "$CMD"
fi

say "Done. Open https://${DOMAIN}  (logs: /var/log/${DOMAIN}.error.log and .server.log)"
