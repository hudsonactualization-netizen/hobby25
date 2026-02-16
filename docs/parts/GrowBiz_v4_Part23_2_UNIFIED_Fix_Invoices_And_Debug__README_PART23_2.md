# Part 23.2 UNIFIED FIX — Invoices + Debug (core_v2)

This fixes the common cause of **Not Found** on:
- /invoices
- /invoices/new

It:
- ensures invoices blueprint is registered in `core_v2/app_v2.py`
- adds debug endpoints: `/health`, `/__routes`
- adds `core_v2/verify_routes.py`
- re-adds/overwrites the invoices module routes + templates + db/pdf services (safe overwrite)

## Install (Termux)
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part23_2_UNIFIED_Fix_Invoices_And_Debug.zip

cd ~/growbiz_v3_stitched_demo/app
unzip -o ~/GrowBiz_v4_Part23_2_UNIFIED_Fix_Invoices_And_Debug.zip -d /tmp/growbiz_part23_2
cp -r /tmp/growbiz_part23_2/patch/. .

# restart core_v2
python -m core_v2.app_v2
```

## Sanity checks
- http://127.0.0.1:5800/health  -> {"ok":true}
- http://127.0.0.1:5800/__routes -> should include /invoices and /invoices/new
- http://127.0.0.1:5800/invoices
- http://127.0.0.1:5800/invoices/new

If `/__routes` does not include invoices routes, run:
```sh
cd ~/growbiz_v3_stitched_demo/app
python core_v2/verify_routes.py
```
