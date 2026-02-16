-- GrowBiz v4 Part 20.1: Publish Registry
CREATE TABLE IF NOT EXISTS publish_jobs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at_utc TEXT NOT NULL,
  updated_at_utc TEXT NOT NULL,
  created_by TEXT NOT NULL,           -- 'client' or 'admin'
  client_token TEXT,                 -- link to client (if any)
  business_name TEXT,
  site_slug TEXT NOT NULL,
  source_path TEXT NOT NULL,          -- folder or zip path for generated site
  target TEXT NOT NULL,               -- 'subdomain'|'github_pages'|'cloudflare_pages'
  custom_domain TEXT,                -- optional
  status TEXT NOT NULL,               -- 'queued'|'publishing'|'pending_dns'|'live'|'failed'
  status_detail TEXT,                -- human-readable reason / next action
  last_error TEXT                     -- raw exception/error text (admin-only)
);

CREATE INDEX IF NOT EXISTS idx_publish_jobs_slug ON publish_jobs(site_slug);
CREATE INDEX IF NOT EXISTS idx_publish_jobs_token ON publish_jobs(client_token);
CREATE INDEX IF NOT EXISTS idx_publish_jobs_status ON publish_jobs(status);
