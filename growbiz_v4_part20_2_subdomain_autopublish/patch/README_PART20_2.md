GrowBiz v4 — Part 20.2: Subdomain Auto-Publish (Local publish + optional public tunnel)

What this does now:
- Processes queued publish jobs where target == 'subdomain'
- Copies generated index.html into: data/published_sites/<slug>/index.html
- Serves it at: http://127.0.0.1:5700/pub/<slug>/
- Marks job status to 'live' with a link in status_detail

Admin run page:
- http://127.0.0.1:5700/admin/publish/run
Click "Process queued jobs now".

Optional: get a real internet link (free):
1) pkg install cloudflared -y
2) cloudflared tunnel --url http://127.0.0.1:5700
3) Copy the https://xxxx.trycloudflare.com link
4) Add to config.json (top-level):
   "public_base_url": "https://xxxx.trycloudflare.com"
New publish jobs will show full links like:
https://xxxx.trycloudflare.com/pub/<slug>/

Install:
1) Copy patch into app folder
2) Run: python apply_part20_2_subdomain_publish.py
3) Restart growbiz
