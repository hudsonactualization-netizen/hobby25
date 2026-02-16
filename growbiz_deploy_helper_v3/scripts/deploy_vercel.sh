#!/usr/bin/env bash
set -euo pipefail
SITE_DIR="${1:-}"
if [[ -z "$SITE_DIR" ]]; then
  echo "Usage: ./scripts/deploy_vercel.sh <path-to-site-folder> [--prod]"
  exit 1
fi
shift || true
echo "Deploying with Vercel from: $SITE_DIR"
cd "$SITE_DIR"
vercel --yes "$@"
