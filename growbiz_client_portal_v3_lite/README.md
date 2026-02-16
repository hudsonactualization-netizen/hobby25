# GrowBiz v3 – Part 09: Client Portal v3 (Lite)

This is a minimal client-facing portal for **change requests**.

## What it does
- Each client gets a **secret link** token (no login).
- Clients submit change requests via a clean form.
- Requests are stored in **SQLite**: `data/portal.db`
- Admin can view requests, update status, and export CSV.
- Optional: sync requests into Part 01 Registry XLSX (ChangeRequests sheet).

## Install & Run (Android / Termux)
```bash
pkg install python -y
cd growbiz_client_portal_v3_lite
pip install -r requirements.txt
python app.py
```
Admin:
- http://127.0.0.1:5500/admin

Sample client portal link (from config.json):
- http://127.0.0.1:5500/c/Gqxy1zAG6C_f08kA

## Add a new client token
```bash
python generate_client_link.py --client_id CL-0002 --business_name "New Business" --contact_whatsapp +2547...
```
Then share the link:
- http://YOUR_HOST/c/<TOKEN>

## Optional: Sync requests to Registry XLSX
```bash
pip install openpyxl
python sync_to_registry.py --registry "GrowBiz_v3_Client_Registry_Template.xlsx"
```

## Next Part (Part 10)
**Client Payments + Subscription Tracking (Lite)**
- a simple payment logging endpoint + invoice reference validation
- “maintenance active / inactive” gating for GrowBiz-managed mode
