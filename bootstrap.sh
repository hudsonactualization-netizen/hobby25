\
#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

echo "== GrowBiz v4 One-Command Bootstrap =="

HOME_DIR="/data/data/com.termux/files/home"
APP_DIR="$HOME_DIR/growbiz_v3_stitched_demo/app"
MASTER_ZIP="$HOME_DIR/GrowBiz_v4_MASTER_UNIFIED_INSTALLER_FULLSTACK_20260213.zip"
MASTER_DIR="$HOME_DIR/growbiz_v4_master"

# 0) Basic checks
if [ ! -f "$MASTER_ZIP" ]; then
  echo "❌ Missing MASTER zip at: $MASTER_ZIP"
  echo "Run: termux-storage-get ~/GrowBiz_v4_MASTER_UNIFIED_INSTALLER_FULLSTACK_20260213.zip"
  exit 1
fi

# 1) Packages
echo
echo "1) Installing packages..."
pkg update -y || true
pkg install -y python termux-services cloudflared sqlite curl unzip || true

# 2) Ensure SVDIR for sv commands
export SVDIR="$PREFIX/var/service"

# 3) Unpack MASTER
echo
echo "2) Unpacking MASTER installer..."
rm -rf "$MASTER_DIR" || true
mkdir -p "$MASTER_DIR"
unzip -o "$MASTER_ZIP" -d "$MASTER_DIR" >/dev/null

# 4) Ensure app dir exists
if [ ! -d "$APP_DIR" ]; then
  echo "❌ App directory not found: $APP_DIR"
  echo "Expected you already have the stitched demo installed."
  echo "Create it first, then re-run bootstrap."
  exit 1
fi

# 5) Run master installer
echo
echo "3) Applying MASTER patch into: $APP_DIR"
cd "$MASTER_DIR"
bash ./install_master.sh "$APP_DIR"

# 6) Install Termux services (Part 69) if present
echo
echo "4) Installing + starting services (Part 69)..."
if [ -f "$APP_DIR/core_v2/termux_service/install_part69_services.sh" ]; then
  bash "$APP_DIR/core_v2/termux_service/install_part69_services.sh"
else
  echo "⚠️ Part 69 installer not found. Services won't be installed."
fi

# 7) Start services
# runsvdir background if needed (Termux-services usually handles)
# but in some setups, user must start it
if ! pgrep -f "runsvdir $PREFIX/var/service" >/dev/null 2>&1; then
  echo "Starting runsvdir..."
  runsvdir "$PREFIX/var/service" >/dev/null 2>&1 &
fi

sv up corev2 2>/dev/null || true
sv up corev2-worker 2>/dev/null || true
sv up cloudflared-growbiz 2>/dev/null || true

echo
echo "Service status:"
sv status corev2 2>/dev/null || true
sv status corev2-worker 2>/dev/null || true
sv status cloudflared-growbiz 2>/dev/null || true

# 8) Sanity checks (local)
echo
echo "5) Sanity check (local endpoints)..."
sleep 1
curl -s -o /dev/null -w "health HTTP %{http_code}\n" http://127.0.0.1:5800/health || true
curl -s -o /dev/null -w "__routes HTTP %{http_code}\n" http://127.0.0.1:5800/__routes || true
curl -s -o /dev/null -w "home HTTP %{http_code}\n" http://127.0.0.1:5800/home || true

echo
echo "✅ Bootstrap complete."
echo "Open locally: http://127.0.0.1:5800/home"
echo "Public URL (tunnel): tail -n 50 ~/cloudflared-growbiz.log"
