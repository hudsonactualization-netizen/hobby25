# GrowBiz v4 — Part 43 (FRESH BUILD) — Plan Enforcement + Quotas + Feature Gates (CoreV2)

Build ID: PART43-20260213-54647b29

Turns CoreV2 into a real SaaS:
- Feature gating (blocks disabled modules)
- Daily quota enforcement per workspace (usage counters)

Depends on:
- Part 40 (system config DB)
- Part 42 (workspace_id context)

Routes added:
- GET /__whoami
- GET /admin/usage

Install:
cd ~
termux-storage-get ~/GrowBiz_v4_Part43_Plan_Enforcement_Quotas_FeatureGates_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch43
unzip -o ~/GrowBiz_v4_Part43_Plan_Enforcement_Quotas_FeatureGates_CoreV2_FRESHBUILD_20260213.zip -d ./_patch43
cp -r ./_patch43/patch/. .

python core_v2/apply_part43_patch.py
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
