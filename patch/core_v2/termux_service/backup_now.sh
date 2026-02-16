#!/data/data/com.termux/files/usr/bin/bash
set -e

APPROOT="/data/data/com.termux/files/home/growbiz_v3_stitched_demo/app"
SRC_DB1="${APPROOT}/core_v2/data/settings.db"
SRC_DB2="${APPROOT}/data/control_panel.db"

TS="$(date -u +%Y%m%d_%H%M%S)"
FALLBACK="/data/data/com.termux/files/home/GrowBizBackups"
SHARED="/data/data/com.termux/files/home/storage/shared/GrowBizBackups"

TARGET="${FALLBACK}"
if [ -d "/data/data/com.termux/files/home/storage/shared" ] && [ -w "/data/data/com.termux/files/home/storage/shared" ]; then
  mkdir -p "${SHARED}" || true
  TARGET="${SHARED}"
fi

mkdir -p "${TARGET}"

# copy sqlite dbs if they exist
if [ -f "${SRC_DB1}" ]; then
  cp -f "${SRC_DB1}" "${TARGET}/settings_${TS}.db"
fi
if [ -f "${SRC_DB2}" ]; then
  cp -f "${SRC_DB2}" "${TARGET}/control_panel_${TS}.db"
fi

# copy config if exists
if [ -f "${APPROOT}/core_v2/data/settings.json" ]; then
  cp -f "${APPROOT}/core_v2/data/settings.json" "${TARGET}/settings_${TS}.json"
fi
if [ -f "${APPROOT}/config.json" ]; then
  cp -f "${APPROOT}/config.json" "${TARGET}/config_${TS}.json"
fi

echo "✅ Backup created in: ${TARGET}"
ls -la "${TARGET}" | tail -n 10
