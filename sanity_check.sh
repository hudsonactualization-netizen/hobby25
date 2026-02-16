#!/data/data/com.termux/files/usr/bin/bash
set -e
echo "== CoreV2 sanity =="
curl -s -i http://127.0.0.1:5800/health | head -20 || true
echo
echo "== Routes sample =="
curl -s http://127.0.0.1:5800/__routes | head -50 || true
