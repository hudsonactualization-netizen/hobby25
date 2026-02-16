# Part 25 — Lead-Gen + Outreach Agent + Leads Inbox (core_v2)

Adds:
- Leads inbox (mini-CRM): /leads
- Add lead form: /leads/new
- Outreach message generator: /leads/outreach/<lead_id>
- Status updates (new/contacted/warm/won/lost)
- Optional CSV import: /leads/import  (name, phone, whatsapp, email, business, category, location)

Storage: core_v2/services/db.py (same SQLite as invoices + bookings)

## Install (Termux)
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part25_LeadGen_Outreach_CRM_CoreV2.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p "$TMPDIR/growbiz_part25"
unzip -o ~/GrowBiz_v4_Part25_LeadGen_Outreach_CRM_CoreV2.zip -d "$TMPDIR/growbiz_part25"
cp -r "$TMPDIR/growbiz_part25/patch/." .

# restart v2
pkill -f "core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
```

## Sanity checks
- http://127.0.0.1:5800/leads
- http://127.0.0.1:5800/leads/new
- http://127.0.0.1:5800/__routes (should include /leads)

## Notes
This is "solo-founder grade" (no auth yet). We'll lock it with login/roles in a later core_v2 part.
