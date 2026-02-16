# GrowBiz core_v2 — Part 23 (Invoice / Quotation Engine)

Adds:
- Invoice + Quotation creation (simple items)
- SQLite storage (core_v2/data/core_v2.db)
- PDF generation (ReportLab)
- Free-tier watermark (configurable)
- Invoices list + detail + PDF download
- WhatsApp share link (uses public_base_url if set)

## Install (Termux)
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part23_Invoice_Quotation_Engine.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p core_v2_backup_$(date +%s)
[ -d core_v2 ] && cp -r core_v2 core_v2_backup_$(date +%s)/ || true

unzip -o ~/GrowBiz_v4_Part23_Invoice_Quotation_Engine.zip -d /tmp/growbiz_part23
cp -r /tmp/growbiz_part23/patch/. .

# run v2 on port 5800
python -m core_v2.app_v2
```

Open:
- Dashboard: http://127.0.0.1:5800/
- New invoice/quote: http://127.0.0.1:5800/invoices/new
- Invoices list: http://127.0.0.1:5800/invoices

## Notes
- Watermark is controlled by core_v2/data/settings.json → `billing.free_watermark_enabled`
- Public link (for WhatsApp share) is controlled by `public_base_url`.
  Example: "https://your-tunnel.trycloudflare.com"
