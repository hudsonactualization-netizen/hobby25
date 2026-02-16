# GrowBiz v3 – Part 12: Cloud Deployment (Free-ish) + Admin Password Gate

This package is the **cloud-ready, password-protected** version of the Part 11 Control Panel.

## What changed vs Part 11
- **Admin password gate**: /admin requires `ADMIN_PASSWORD`
- Session security via `FLASK_SECRET_KEY`
- Production server: **gunicorn**
- Cloud configs included: **Dockerfile**, **Procfile**, **render.yaml**, **koyeb.yaml**

## Local run (same as before)
```bash
pip install -r requirements.txt
python app.py
```
Admin (local):
- http://127.0.0.1:5700/admin

## 1) Set your admin password (REQUIRED for cloud)
Set these environment variables on your host:
- `ADMIN_PASSWORD` = strong password
- `FLASK_SECRET_KEY` = long random secret

Example (local):
```bash
export ADMIN_PASSWORD="ChangeMe-Strong-123"
export FLASK_SECRET_KEY="very-long-random-string"
python app.py
```

## 2) Deploy option A: Koyeb (Hobby plan includes a free web service)
**Recommended** if you want a simple always-on deployment.

High level steps:
1) Create a new GitHub repo and push this folder
2) In Koyeb, deploy from GitHub (Python buildpack) or use `koyeb.yaml`
3) Set env vars:
   - `ADMIN_PASSWORD`
   - `FLASK_SECRET_KEY`
4) Deploy → open the URL → /admin/login

## 3) Deploy option B: Render (free tier Flask deployment)
High level steps:
1) Push to GitHub
2) Render → New Web Service → connect repo
3) Build: `pip install -r requirements.txt`
4) Start: `gunicorn app:app --bind 0.0.0.0:$PORT`
5) Add env vars `ADMIN_PASSWORD` and `FLASK_SECRET_KEY`

## 4) Phone access (realistic)
- Once deployed, you can open Admin on your phone using the live URL.
- Share client links `/c/<TOKEN>` and `/p/<TOKEN>` with clients.

## Security notes (important)
- Do NOT share `/admin/login` password with clients.
- Tokens are “secret links” — treat them like passwords.
- Always set a strong `FLASK_SECRET_KEY` in cloud.

## Files
- `app.py` – secure control panel
- `render.yaml` – Render blueprint
- `koyeb.yaml` – Koyeb manifest (best-effort)
- `Dockerfile` – container deploy option
- `Procfile` – Proc-based platforms

Next Part (Part 13): **Domain + HTTPS + Custom URL setup for the control panel** (so it looks like a real product).
