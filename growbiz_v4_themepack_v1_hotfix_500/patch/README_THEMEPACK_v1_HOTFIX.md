ThemePack v1 Hotfix (Internal Server Error)

This hotfix hardens imports for the /admin/theme/preview route:
- Ensures `request` is imported from Flask
- Ensures `json` is imported

Install:
1) Copy into app folder
2) Run: python apply_themepack_hotfix_imports.py
3) Restart growbiz

Then re-open preview links.
