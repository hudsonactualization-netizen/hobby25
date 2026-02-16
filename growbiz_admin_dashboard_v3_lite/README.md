# GrowBiz v3 – Part 08: Admin Dashboard v3 (Lite)

This is a phone-friendly local Admin Dashboard that reads your Part 01 Registry (.xlsx) and helps you export a client JSON for Part 04.

## What it does
- Upload Registry XLSX
- View Clients / Sites / Payments / Change Requests
- Export Factory input JSON for a selected client (download button)

## Install & Run (Android / Termux)
```bash
pkg update -y
pkg install python -y
pip install -r requirements.txt
python app.py
```
Open in your phone browser:
- http://127.0.0.1:5000

## Install & Run (Windows/Mac/Linux)
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open:
- http://127.0.0.1:5000

## Using it
1) Click **Choose file** → select your Registry XLSX
2) Click **Upload**
3) Use tabs to view tables
4) Enter a `client_id` (e.g., CL-0001) and click **Download JSON**
5) Use that JSON with Part 04 Factory:
```bash
python factory.py --input <downloaded-json>
```

## Next Part (Part 09)
**Client Portal v3 (Lite)**
- a minimal login-less portal per client (share a secret link)
- clients can submit change requests that land into your ChangeRequests table (CSV first)
