#!/data/data/com.termux/files/usr/bin/bash
set -e

APPROOT="/data/data/com.termux/files/home/growbiz_v3_stitched_demo/app"
PREFIX_BIN="/data/data/com.termux/files/usr/bin"
SVDIR="${PREFIX}/var/service"

mkdir -p "${SVDIR}/corev2" "${SVDIR}/corev2-worker" "${SVDIR}/cloudflared-growbiz"

# corev2 app service
cat > "${SVDIR}/corev2/run" <<'EOF'
#!/data/data/com.termux/files/usr/bin/sh
LOG="/data/data/com.termux/files/home/corev2.log"
cd /data/data/com.termux/files/home/growbiz_v3_stitched_demo/app
exec sh -c "python -m core_v2.app_v2 2>&1 | tee -a $LOG"
EOF
chmod +x "${SVDIR}/corev2/run"

# worker service
cat > "${SVDIR}/corev2-worker/run" <<'EOF'
#!/data/data/com.termux/files/usr/bin/sh
LOG="/data/data/com.termux/files/home/corev2-worker.log"
cd /data/data/com.termux/files/home/growbiz_v3_stitched_demo/app
exec sh -c "python -m core_v2.worker 2>&1 | tee -a $LOG"
EOF
chmod +x "${SVDIR}/corev2-worker/run"

# cloudflared service (tunnel -> corev2 :5800)
cat > "${SVDIR}/cloudflared-growbiz/run" <<'EOF'
#!/data/data/com.termux/files/usr/bin/sh
LOG="/data/data/com.termux/files/home/cloudflared-growbiz.log"
exec sh -c "cloudflared tunnel --url http://127.0.0.1:5800 2>&1 | tee -a $LOG"
EOF
chmod +x "${SVDIR}/cloudflared-growbiz/run"

echo "✅ Services installed at: ${SVDIR}"
echo "Next:"
echo "  export SVDIR=$PREFIX/var/service"
echo "  sv up corev2"
echo "  sv up corev2-worker"
echo "  sv up cloudflared-growbiz"
