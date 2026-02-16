# Part 24 — Booking Bot (core_v2)

Adds a simple services booking system:
- Public booking form: /book/new
- Booking confirmation: /book/<booking_id>
- Admin list + status updates: /book (and /book?status=pending|confirmed|done|canceled)

Storage: core_v2/services/db.py (same SQLite file as invoices)

## Install (Termux)
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part24_Booking_Bot_CoreV2.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p "$TMPDIR/growbiz_part24"
unzip -o ~/GrowBiz_v4_Part24_Booking_Bot_CoreV2.zip -d "$TMPDIR/growbiz_part24"
cp -r "$TMPDIR/growbiz_part24/patch/." .

# restart v2
pkill -f "core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
```

## Sanity check
- http://127.0.0.1:5800/book/new
- http://127.0.0.1:5800/book
