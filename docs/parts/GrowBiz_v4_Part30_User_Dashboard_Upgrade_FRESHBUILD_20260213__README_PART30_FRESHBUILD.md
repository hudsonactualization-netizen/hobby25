# GrowBiz v4 — Part 30 (FRESH BUILD) — CoreV2 User Dashboard + Upgrade Flow

Build ID: FRESHBUILD-20260213-227f6c88

Adds:
- `/app`      → User dashboard
- `/upgrade`  → Upgrade/plan selection

Idempotent patch (safe to re-apply).

## Install (Termux)

```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part30_User_Dashboard_Upgrade_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch30
unzip -o ~/GrowBiz_v4_Part30_User_Dashboard_Upgrade_FRESHBUILD_20260213.zip -d ./_patch30
cp -r ./_patch30/patch/. .

python core_v2/apply_part30_patch.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
```

## Verify

- http://127.0.0.1:5800/app
- http://127.0.0.1:5800/upgrade
- http://127.0.0.1:5800/__routes
