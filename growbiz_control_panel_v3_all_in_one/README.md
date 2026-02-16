# GrowBiz v3 – Part 11: All-in-One Control Panel (Working)

This combines:
- Admin dashboard (Registry upload/view + Export Factory JSON)
- Client Portal (Change Requests)
- Payments + Subscriptions

## Run (Termux / Android)
```bash
pkg install python -y
cd growbiz_control_panel_v3_all_in_one
pip install -r requirements.txt
python app.py
```
Open Admin:
- http://127.0.0.1:5700/admin

Client links (from config.json):
- Change Requests: http://127.0.0.1:5700/c/<TOKEN>
- Payments: http://127.0.0.1:5700/p/<TOKEN>

Sample token included:
- OfTnP7JctQ6mwRpb

## Workflow
1) Upload Registry XLSX in Admin
2) Generate token for client → send /c/ token + /p/ token links
3) Export Factory JSON for client → use Part 04 to generate site
4) Deploy using Part 05 → paste URL into Registry
5) Use Control Panel to manage change requests + payments

## Next Part (Part 12)
**Deployment to the Cloud (Free) + Phone Access**
- deploy this control panel to free hosting (Render/Fly/railway alternatives)
- set a password gate for admin page
