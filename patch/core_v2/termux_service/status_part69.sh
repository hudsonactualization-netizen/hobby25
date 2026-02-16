#!/data/data/com.termux/files/usr/bin/bash
export SVDIR=$PREFIX/var/service
echo "== service status =="
sv status corev2 2>/dev/null || true
sv status corev2-worker 2>/dev/null || true
sv status cloudflared-growbiz 2>/dev/null || true
echo
echo "== core routes =="
curl -s -o /dev/null -w "health HTTP %{http_code}\n" http://127.0.0.1:5800/health || true
curl -s -o /dev/null -w "routes HTTP %{http_code}\n" http://127.0.0.1:5800/__routes || true
