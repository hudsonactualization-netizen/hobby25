# Part 60 — Quick install checklist (VPS)

## 1) Copy project to /opt/growbiz
- You can upload zip, scp, or git clone.
- Ensure /opt/growbiz contains:
  - core_v2/
  - deploy/

## 2) Python venv
python3 -m venv .venv
. .venv/bin/activate
pip install -U pip
pip install flask gunicorn

## 3) Configure .env
cp deploy/.env.example .env
nano .env

## 4) systemd
sudo cp deploy/systemd/growbiz-corev2.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now growbiz-corev2
sudo systemctl status growbiz-corev2 --no-pager

## 5) nginx (optional)
sudo cp deploy/nginx/growbiz.conf /etc/nginx/sites-available/growbiz.conf
sudo ln -sf /etc/nginx/sites-available/growbiz.conf /etc/nginx/sites-enabled/growbiz.conf
sudo nginx -t && sudo systemctl reload nginx

## 6) Backups
bash deploy/backup/backup_daily.sh
(cron recommended)
