#!/data/data/com.termux/files/usr/bin/bash
# GrowBiz Part 13 — DNS/HTTPS quick checks (Termux)
set -e

DOMAIN="${1:-panel.yourdomain.com}"

echo "Installing dnsutils (dig)..."
pkg install dnsutils -y >/dev/null 2>&1 || true

echo "== CNAME for $DOMAIN =="
dig "$DOMAIN" CNAME +short || true

echo "== A/AAAA for $DOMAIN =="
dig "$DOMAIN" A +short || true
dig "$DOMAIN" AAAA +short || true

echo "== HTTPS headers =="
pkg install curl -y >/dev/null 2>&1 || true
curl -I "https://$DOMAIN" || true
