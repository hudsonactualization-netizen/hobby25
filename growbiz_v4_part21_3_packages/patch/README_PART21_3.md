GrowBiz v4 — Part 21.3: Website Packages (Basic/Standard/Premium) + Self-Serve Requests

Adds:
- /pricing public packages page
- /request/package/<pkg_id> self-serve request form (writes to data/package_requests.json)
- /admin/packages (edit packages JSON)
- /admin/package-requests (view inbound requests)

Install:
1) Copy patch into app folder
2) Run: python apply_part21_3_packages.py
3) Restart growbiz

Notes:
- Uses contact_whatsapp from config.json clients[0] if present for WhatsApp CTA buttons.
