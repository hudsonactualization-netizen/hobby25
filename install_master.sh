#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

# GrowBiz v4 MASTER Unified Installer (Full Stack)
# Usage:
#   bash install_master.sh /path/to/growbiz_v3_stitched_demo/app
#
# Example:
#   bash install_master.sh ~/growbiz_v3_stitched_demo/app

APP_DIR="${1:-}"
if [ -z "$APP_DIR" ]; then
  echo "❌ Missing APP_DIR. Example: bash install_master.sh ~/growbiz_v3_stitched_demo/app"
  exit 1
fi
if [ ! -d "$APP_DIR" ]; then
  echo "❌ APP_DIR not found: $APP_DIR"
  exit 1
fi

echo "== GrowBiz v4 MASTER INSTALL =="
echo "Target: $APP_DIR"
echo

# 1) Copy patch
echo "1) Copying patch..."
cp -r ./patch/. "$APP_DIR"/

# 2) Run migrations (idempotent)
echo "2) Running migrations (best effort)..."
if [ -d "$APP_DIR/core_v2/migrations" ]; then
  for f in "$APP_DIR"/core_v2/migrations/*.py; do
    [ -e "$f" ] || continue
    echo "  - python $(basename "$f")"
    python "$f" || echo "    (warning) migration failed; continuing"
  done
fi

# 3) Run apply scripts (idempotent)
echo "3) Running apply scripts (best effort)..."
for f in "$APP_DIR"/core_v2/apply_part*.py "$APP_DIR"/core_v2/apply_*.py; do
  [ -e "$f" ] || continue
  echo "  - python $(basename "$f")"
  python "$f" || echo "    (warning) apply failed; continuing"
done

# 4) Quick compile checks
echo "4) Syntax checks..."
python -m py_compile "$APP_DIR/core_v2/app_v2.py" || true
if [ -f "$APP_DIR/app.py" ]; then
  python -m py_compile "$APP_DIR/app.py" || true
fi

echo
echo "✅ MASTER install finished."
echo "Next run (CoreV2):"
echo "  cd "$APP_DIR""
echo "  pkill -f "python -m core_v2.app_v2" 2>/dev/null || true"
echo "  python -m core_v2.app_v2"
