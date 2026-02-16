
CREATE TABLE IF NOT EXISTS domains (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  client_id TEXT,
  domain_name TEXT,
  mode TEXT,
  status TEXT,
  verification_token TEXT,
  created_at_utc TEXT
);
