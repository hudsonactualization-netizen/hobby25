#!/usr/bin/env bash
set -euo pipefail
SITE_DIR="${1:-}"
if [[ -z "$SITE_DIR" ]]; then
  echo "Usage: ./scripts/deploy_netlify.sh <path-to-site-folder>"
  exit 1
fi
echo "Deploying with Netlify from: $SITE_DIR"
netlify deploy --dir "$SITE_DIR" --prod
