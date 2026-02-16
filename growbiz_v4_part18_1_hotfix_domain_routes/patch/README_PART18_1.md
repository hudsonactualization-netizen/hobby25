GrowBiz v4 – Part 18.1 Hotfix: Wire Domain Routes

Fixes:
- Adds Flask routes for /domain/start, /domain/dns, /domain/status to your existing app.py without overwriting it.

Install:
1) Copy files into app folder
2) Run: python apply_part18_routes.py
3) Restart growbiz service

Then open:
- http://127.0.0.1:5700/domain/start
