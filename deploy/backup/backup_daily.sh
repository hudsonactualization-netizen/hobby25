#!/usr/bin/env bash
set -euo pipefail

BASE="/opt/growbiz"
BACKUP_DIR="$BASE/backups"
DATE="$(date -u +%Y%m%d_%H%M%S)"

mkdir -p "$BACKUP_DIR"

# CoreV2 DB
DB1="$BASE/core_v2/data/settings.db"
if [ -f "$DB1" ]; then
  cp "$DB1" "$BACKUP_DIR/settings_${DATE}.db"
fi

# Optional v3 DB (if present)
DB2="$BASE/data/control_panel.db"
if [ -f "$DB2" ]; then
  cp "$DB2" "$BACKUP_DIR/control_panel_${DATE}.db"
fi

# Keep last 30 backups
ls -1t "$BACKUP_DIR"/*.db 2>/dev/null | tail -n +31 | xargs -r rm -f

echo "✅ Backup complete: $BACKUP_DIR"
