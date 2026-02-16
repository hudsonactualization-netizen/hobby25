# GrowBiz v3 — Stitched Demo (with 1 sample client)

This is a runnable demo of the stitched system:
- Registry XLSX preloaded (1 client)
- All-in-one Control Panel (admin + client portals)
- Cloud-ready (Render YAML included)

## Run locally (Android / Termux)
```bash
pkg install python -y
cd growbiz_v3_stitched_demo/app
pip install -r requirements.txt
python seed_demo.py   # optional
python app.py
```

Open:
- Admin: http://127.0.0.1:5700/admin
- Client change: http://127.0.0.1:5700/c/8kb2kDRzVUVkq0bR
- Client pay:    http://127.0.0.1:5700/p/8kb2kDRzVUVkq0bR

## Deploy to get a real public link (Render)
1) Create a GitHub repo and upload the **app/** folder contents
2) Render → New → Blueprint → point to repo (uses render.yaml)
3) Set env vars:
   - ADMIN_PASSWORD (strong)
   - FLASK_SECRET_KEY (random long string)
4) Deploy → Render gives you a link like: https://<service>.onrender.com
