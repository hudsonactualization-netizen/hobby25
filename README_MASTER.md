# GrowBiz v4 — MASTER Unified Installer (Full Stack)
Build date: 2026-02-13

This bundle consolidates **all v4 parts available in this build environment** into a single patch + installer.
It is designed to be applied onto your existing folder:

`~/growbiz_v3_stitched_demo/app`

## What’s inside
- `/patch/` — merged patch output (CoreV2 + supporting scripts/templates)
- `/docs/parts/` — collected READMEs from each part zip
- `install_master.sh` — one-shot install script
- `sanity_check.sh` — quick curl checks

## Install (Termux)
1) Get the zip into Termux (Downloads → Termux):
   - Use: `termux-storage-get ~/GrowBiz_v4_MASTER_UNIFIED_INSTALLER_FULLSTACK_20260213.zip`

2) Unzip and run:
```bash
cd ~
unzip -o GrowBiz_v4_MASTER_UNIFIED_INSTALLER_FULLSTACK_20260213.zip -d growbiz_v4_master
cd growbiz_v4_master
bash install_master.sh ~/growbiz_v3_stitched_demo/app
```

3) Start CoreV2:
```bash
cd ~/growbiz_v3_stitched_demo/app
python -m core_v2.app_v2
```

4) Sanity:
```bash
bash ~/growbiz_v4_master/sanity_check.sh
```

## Notes
- Installer is **idempotent** (safe to re-run).
- If you use Termux services (Part 69), you can restart:
  `pkill -f "python -m core_v2.app_v2"` then run service again or start manually.

## Manifest (parts included)
Total part zips found: 76
