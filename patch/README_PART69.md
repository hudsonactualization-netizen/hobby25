# GrowBiz v4 — Part 69 (FRESH BUILD)
# Termux Service Pack: CoreV2 App + Worker + Cloudflared + Backups
Build ID: PART69-20260213-ee670a3c

Purpose:
Make your GrowBiz CoreV2 setup *stay alive* with minimum friction:
- runit services for:
  - corev2 (python -m core_v2.app_v2) on :5800
  - corev2-worker (python -m core_v2.worker)
  - cloudflared-growbiz (tunnel -> corev2)
- backup scripts:
  - daily db backup (settings.db + any sqlite dbs)
  - export backups to ~/storage/shared/GrowBizBackups (if storage permission ok)
- status helpers

This part is designed for:
- Laptop server (best) OR phone (works but Android may kill background processes)
- Free path (named tunnel optional; quick tunnels still work but expire/change)

---
## Install (Termux)
1) Ensure services:
pkg install termux-services -y

2) Apply patch:
cd ~
termux-storage-get ~/GrowBiz_v4_Part69_Termux_ServicePack_CoreV2_AppV2_Worker_Cloudflared_Backups_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch69
unzip -o ~/GrowBiz_v4_Part69_Termux_ServicePack_CoreV2_AppV2_Worker_Cloudflared_Backups_FRESHBUILD_20260213.zip -d ./_patch69
cp -r ./_patch69/patch/. .

3) Install services:
bash core_v2/termux_service/install_part69_services.sh

4) Start:
export SVDIR=$PREFIX/var/service
sv up corev2
sv up corev2-worker
sv up cloudflared-growbiz

5) Check:
sv status corev2 corev2-worker cloudflared-growbiz
tail -n 80 ~/corev2.log
tail -n 80 ~/corev2-worker.log
tail -n 80 ~/cloudflared-growbiz.log

6) Backup (manual test):
bash core_v2/termux_service/backup_now.sh

---
## Where to open
Local:
- http://127.0.0.1:5800/
- http://127.0.0.1:5800/home (marketing page, Part 68)
- http://127.0.0.1:5800/admin/jobs (queue UI, Part 67)

Public:
- Your tunnel URL printed in ~/cloudflared-growbiz.log
(If you later set a named tunnel with a stable hostname, you will use that hostname.)

---
## Notes
- If you run *both* app.py (:5700) and core_v2 (:5800), keep them separate.
- Backup path prefers shared storage folder if available; otherwise uses ~/GrowBizBackups.
