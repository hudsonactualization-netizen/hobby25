# Security checklist for GrowBiz Control Panel (Cloud)

## Must-do
- Set `ADMIN_PASSWORD` (strong, unique)
- Set `FLASK_SECRET_KEY` (long random)
- Keep client tokens secret (treat like passwords)
- Use HTTPS only (platform should redirect HTTP→HTTPS automatically on custom domain; verify)

## Strong recommendations
- Do not expose /admin without password
- Start with Cloudflare DNS-only for the control panel hostname during TLS provisioning
- Keep database private (SQLite stays inside your app storage)
- Regularly export CSV backups (payments + requests)

## Optional upgrades (later)
- Add 2FA to your hosting account
- Add allowlist IPs for /admin (only if your IP is stable)
- Add audit log table (Part 15+)
