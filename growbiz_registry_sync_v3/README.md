# GrowBiz v3 – Part 06: Registry Sync Helpers (Working)

This package connects your Registry (Part 01) with your Factory (Part 04) and Deploy Helper (Part 05).

## What you get
1) `export_client_json.py`
   - Reads your Registry XLSX (Clients + Sites)
   - Exports one client into the JSON format needed by Part 04

2) `import_deploy_result.py`
   - Reads `deploy_result.json` from Part 05
   - Generates a paste-ready CSV update for the Registry Sites row

## Requirements
- Python 3
- `openpyxl` for registry export:
  - Install: `pip install openpyxl`

## Export a client (Registry -> Factory input JSON)
```bash
python export_client_json.py --registry "GrowBiz_v3_Client_Registry_Template.xlsx" --client_id CL-0001
```
Output:
- `outputs/CL-0001_client_export.json`

Use it with Part 04:
```bash
python factory.py --input outputs/CL-0001_client_export.json
```

## Import deploy result (Deploy -> Registry update)
```bash
python import_deploy_result.py --deploy_result "deploy_result.json"
```
Output:
- `outputs/registry_sites_update.csv`

Copy `deploy_url` into Registry → Sites.deploy_url.

## Samples
- `samples/SAMPLE_registry.xlsx`
- `samples/SAMPLE_deploy_result.json`

## Next Part (Part 07)
**Policy + Invoice + Payment Pack**
- ready-to-send WhatsApp scripts
- invoice template (KES)
- policy docs your clients can read (domain/hosting/maintenance)
