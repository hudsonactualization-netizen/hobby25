# GrowBiz v4 — Part 69 (FRESH BUILD)
# Production Deployment Lock-In Pack (VPS + Cloudflare Named Tunnel + Services)
Build ID: PART69-20260213-5fa717e2

This pack gives you "always-on" deployment templates:
- Gunicorn (CoreV2 app) + systemd
- Nginx reverse proxy (optional)
- Cloudflare named tunnel config (cloudflared service)
- Backup cron + restore notes
- Environment file templates

Assumptions:
- VPS Linux (Ubuntu/Debian)
- You will buy a domain OR use Cloudflare tunnel hostname (recommended)
- You can run CoreV2 on :5800 behind nginx :80/:443

Files:
- deploy/systemd/growbiz-corev2.service
- deploy/systemd/cloudflared-growbiz.service
- deploy/nginx/growbiz.conf
- deploy/cloudflared/config.yml
- deploy/scripts/backup_daily.sh
- deploy/scripts/restore_latest.sh
- deploy/ENV.example

IMPORTANT:
These are templates. You will edit domain/tunnel-name paths.

