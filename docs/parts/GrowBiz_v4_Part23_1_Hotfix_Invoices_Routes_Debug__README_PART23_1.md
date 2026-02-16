# Part 23.1 Hotfix — Invoices Routes + Debug

Fixes:
- Ensures invoices blueprint is registered inside core_v2/app_v2.py
Adds:
- /health
- /__routes (JSON list of routes)
- verify_routes.py helper

## Install
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part23_1_Hotfix_Invoices_Routes_Debug.zip

cd ~/growbiz_v3_stitched_demo/app
unzip -o ~/GrowBiz_v4_Part23_1_Hotfix_Invoices_Routes_Debug.zip -d /tmp/growbiz_part23_1
cp -r /tmp/growbiz_part23_1/patch/. .

python -m core_v2.app_v2
```

## Quick checks
- http://127.0.0.1:5800/health  -> {"ok":true}
- http://127.0.0.1:5800/__routes -> should include /invoices and /invoices/new
