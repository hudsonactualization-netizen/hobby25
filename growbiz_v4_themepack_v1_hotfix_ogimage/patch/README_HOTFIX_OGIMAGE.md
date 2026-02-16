ThemePack v1 Hotfix: Relax og_image requirement

Fixes 500 error on /admin/theme/preview caused by quality_validator requiring meta['og_image'].
This hotfix makes og_image optional (allowed to be empty).

Install:
1) Copy into app folder
2) Restart growbiz (or rerun python app.py)
