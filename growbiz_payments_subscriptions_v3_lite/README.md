# GrowBiz v3 – Part 10: Payments + Subscriptions (Lite)

This local app lets clients submit payment confirmations and lets you confirm payments + manage maintenance subscriptions.

## Features
- Client payment form (secret link token): `/p/<TOKEN>`
- Admin dashboard: `/admin`
- Confirm / reject payments
- Add maintenance subscriptions (active/inactive)
- Export CSVs
- Optional: sync confirmed payments into Part 01 Registry XLSX Payments sheet

## Install & Run (Android / Termux)
```bash
pkg install python -y
cd growbiz_payments_subscriptions_v3_lite
pip install -r requirements.txt
python app.py
```
Admin:
- http://127.0.0.1:5600/admin

Sample client payment link (from config.json):
- http://127.0.0.1:5600/p/RQ5SlDrfg6GibvNH

## Optional: Sync confirmed payments to Registry XLSX
```bash
pip install openpyxl
python sync_payments_to_registry.py --registry "GrowBiz_v3_Client_Registry_Template.xlsx"
```

## Next Part (Part 11)
**All-in-One Control Panel**
- combines Part 08 (Admin) + Part 09 (Portal) + Part 10 (Payments)
- single server, single database, unified client tokens
