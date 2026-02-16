# GrowBiz core_v2 — Part 22 (Dashboard Core)

This patch creates a clean `core_v2/` app inside your existing GrowBiz project.

## Install (Termux)
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part22_CoreV2_Dashboard.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p core_v2_backup_$(date +%s)
[ -d core_v2 ] && cp -r core_v2 core_v2_backup_$(date +%s)/ || true

unzip -o ~/GrowBiz_v4_Part22_CoreV2_Dashboard.zip -d /tmp/growbiz_part22
cp -r /tmp/growbiz_part22/patch/. .

# run test on port 5800
python -m core_v2.app_v2
```

Open:
- http://127.0.0.1:5800/

## Notes
- This runs separately from v1 (5700). Safe to test.
- Later we can switch your `sv` service to run core_v2 once stable.
