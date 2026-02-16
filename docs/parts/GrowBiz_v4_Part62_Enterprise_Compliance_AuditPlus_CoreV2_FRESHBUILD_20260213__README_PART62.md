# GrowBiz v4 — Part 62 (FRESH BUILD)
# Enterprise / Compliance Layer — Audit+ Policies + Admin Actions — CoreV2
Build ID: PART62-20260213-15881dfc

Adds:
- Extended audit log for CoreV2 (admin actions + system events)
- Policy controls (allow/deny exports, allow/deny public links, maintenance windows)
- Admin actions registry: every admin POST endpoint can log an event
- UI pages:
  - /admin/audit_plus
  - /admin/policies

New routes:
- GET  /admin/audit_plus
- GET  /admin/policies
- POST /admin/policies

Install:
cd ~
termux-storage-get ~/GrowBiz_v4_Part62_Enterprise_Compliance_AuditPlus_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch62
unzip -o ~/GrowBiz_v4_Part62_Enterprise_Compliance_AuditPlus_CoreV2_FRESHBUILD_20260213.zip -d ./_patch62
cp -r ./_patch62/patch/. .

python core_v2/migrations/part62_audit_policies_migrate.py
python core_v2/apply_part62_enterprise.py

pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity:
curl -i http://127.0.0.1:5800/admin/audit_plus | head
curl -i http://127.0.0.1:5800/admin/policies | head
