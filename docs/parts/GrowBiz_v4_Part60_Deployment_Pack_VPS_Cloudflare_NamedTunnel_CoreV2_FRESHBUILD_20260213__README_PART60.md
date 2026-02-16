# GrowBiz v4 — Part 60 (FRESH BUILD)
# Deployment Pack (VPS-ready) + Cloudflare Named Tunnel option — CoreV2
Build ID: PART60-20260213-41168aa3

This part does NOT change app features. It ships:
- A production-ish deployment scaffold (Linux VPS) using:
  - gunicorn (WSGI server)
  - systemd service
  - nginx reverse proxy (optional but recommended)
- Optional Cloudflare Named Tunnel config (stable URL) for:
  - VPS or home/laptop server (if you want stable public URL without exposing IP)
- Daily backup script for SQLite DB(s)
- Security sanity defaults + .env template

Target audience:
- You (solo founder) moving from Termux dev to "always-on" VPS OR a stable laptop server.

Works with:
- CoreV2 (port 5800 in dev)
- Your existing growbiz_v3_stitched_demo/app folder (CoreV2 is inside)

────────────────────────────────────────────────────────────
A) VPS Deploy (Recommended when you have money)
────────────────────────────────────────────────────────────
1) On VPS (Ubuntu/Debian):
   sudo apt update
   sudo apt install -y python3 python3-venv python3-pip nginx

2) Create app user + folders:
   sudo useradd -m -s /bin/bash growbiz || true
   sudo mkdir -p /opt/growbiz
   sudo chown -R growbiz:growbiz /opt/growbiz

3) Copy your repo/project to /opt/growbiz (scp/git).
   The folder should contain: core_v2/app_v2.py etc.

4) Create venv + install deps:
   sudo -u growbiz bash -lc '
     cd /opt/growbiz &&
     python3 -m venv .venv &&
     . .venv/bin/activate &&
     pip install -U pip &&
     pip install -r requirements.txt || true &&
     pip install flask gunicorn
   '

5) Create .env:
   sudo -u growbiz bash -lc 'cd /opt/growbiz && cp deploy/.env.example .env'

6) Install systemd service:
   sudo cp deploy/systemd/growbiz-corev2.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now growbiz-corev2
   sudo systemctl status growbiz-corev2 --no-pager

7) Nginx (optional but recommended):
   sudo cp deploy/nginx/growbiz.conf /etc/nginx/sites-available/growbiz.conf
   sudo ln -sf /etc/nginx/sites-available/growbiz.conf /etc/nginx/sites-enabled/growbiz.conf
   sudo nginx -t && sudo systemctl reload nginx

Now your app is at:
- http://SERVER_IP/  (if nginx enabled)
- http://127.0.0.1:8000 (gunicorn local)

────────────────────────────────────────────────────────────
B) Cloudflare Named Tunnel (free account) — Stable URL
────────────────────────────────────────────────────────────
On any always-on machine (VPS or laptop):
1) Create Cloudflare account (free).
2) Install cloudflared.
3) Create named tunnel + config.yml
4) Run via system service (systemd on VPS, runit on Termux)

We included examples in:
- deploy/cloudflared/config.yml.example
- deploy/systemd/cloudflared-growbiz.service

────────────────────────────────────────────────────────────
C) Backups
────────────────────────────────────────────────────────────
We include a daily backup script for SQLite DBs:
- core_v2/data/settings.db (CoreV2)
- (optional) app/data/control_panel.db (v3 stitched demo)

Run:
bash deploy/backup/backup_daily.sh

Or schedule:
crontab -e
0 2 * * * /opt/growbiz/deploy/backup/backup_daily.sh >/tmp/growbiz_backup.log 2>&1

────────────────────────────────────────────────────────────
Sanity checks (VPS)
────────────────────────────────────────────────────────────
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/__routes | head

Notes
- SQLite is fine early-phase. For heavy scale, migrate later to Postgres.
- If using laptop-as-server, the uptime is limited by power/internet.
