# GrowBiz v4 — One‑Command Bootstrap (Termux)
Build ID: BOOTSTRAP-20260213-cb88089d

This package gives you **one command** that:
- installs required Termux packages (python, termux-services, cloudflared, sqlite)
- unpacks the MASTER unified installer zip
- runs the master installer into your app directory
- installs + starts runit services (corev2 + worker + cloudflared)
- runs a sanity check

## What you need to do manually (Android permission limitation)
You must first move the MASTER zip into Termux home using:
`termux-storage-get`

## Steps (copy/paste)

### 0) (Optional but recommended) Storage permission
```bash
termux-setup-storage
```

### 1) Put BOTH zips into Termux home (do this twice)
Pick each file from Downloads when prompted.
```bash
cd ~
termux-storage-get ~/GrowBiz_v4_MASTER_UNIFIED_INSTALLER_FULLSTACK_20260213.zip
termux-storage-get ~/GrowBiz_v4_BOOTSTRAP_ONE_COMMAND_20260213.zip
```

### 2) Run the bootstrap (ONE command)
```bash
cd ~
unzip -o GrowBiz_v4_BOOTSTRAP_ONE_COMMAND_20260213.zip -d growbiz_bootstrap
bash ~/growbiz_bootstrap/bootstrap.sh
```

## Where it installs
- App target folder: `~/growbiz_v3_stitched_demo/app`
- Master installer extracted into: `~/growbiz_v4_master/`
- Logs:
  - `~/corev2.log`
  - `~/corev2-worker.log`
  - `~/cloudflared-growbiz.log`

## After bootstrap
Open locally:
- http://127.0.0.1:5800/
- http://127.0.0.1:5800/home
- http://127.0.0.1:5800/__routes

Public URL:
- read from: `tail -n 50 ~/cloudflared-growbiz.log`
