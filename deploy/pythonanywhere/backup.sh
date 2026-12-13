#!/usr/bin/env bash
# Back up the SQLite database and uploads to ~/backups (keeps the last 14).
# Schedule it daily from the PythonAnywhere "Tasks" page:
#     bash /home/<username>/nyayasathi/deploy/pythonanywhere/backup.sh
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DEST="${HOME}/backups"
STAMP="$(date +%Y%m%d-%H%M%S)"
mkdir -p "$DEST"

# sqlite3 ".backup" makes a consistent copy even while the app is running
python3 - "$PROJECT_DIR/data/nyayasathi.db" "$DEST/nyayasathi-$STAMP.db" <<'PY'
import sqlite3, sys
src, dst = sys.argv[1], sys.argv[2]
with sqlite3.connect(src) as s, sqlite3.connect(dst) as d:
    s.backup(d)
PY
tar -czf "$DEST/uploads-$STAMP.tar.gz" -C "$PROJECT_DIR/data" uploads 2>/dev/null || true

ls -1t "$DEST"/nyayasathi-*.db 2>/dev/null | tail -n +15 | xargs -r rm -f
ls -1t "$DEST"/uploads-*.tar.gz 2>/dev/null | tail -n +15 | xargs -r rm -f
echo "Backup written to $DEST ($STAMP)"
