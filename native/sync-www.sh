#!/usr/bin/env bash
# Refresh native/www/ from the master web build (repo root = kanagawa-app/).
# MIKATA flight checklist A3: copy EVERY file index.html loads.
# Exclusions (Capacitor does not use them): sw.js, manifest.webmanifest.
# Abort if any source file is missing — never build with a silent gap.
# SRC is the parent of this native/ dir INSIDE the repo (no repo-external refs).
set -euo pipefail
APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
NATIVE_DIR="$(cd "$(dirname "$0")" && pwd)"
WWW_DIR="$NATIVE_DIR/www"
SRC="$APP_DIR"
FILES=(
  index.html terms.html privacy.html firebase-config.js version.json
  campus-map-yokohama.jpg campus-map-minatomirai.jpg campus-map-shonan.jpg splash-v4.jpg favicon.ico courses-light.js
  courses-rich-1.js
  courses-rich-2.js
  courses-rich-3.js
  courses-rich-4.js
  courses-rich-5.js
  courses-rich-6.js
  courses-rich-7.js
  courses-rich-8.js
  courses-rich-9.js
  courses-rich-10.js
  courses-rich-11.js
  courses-rich-12.js
  courses-rich-13.js
  courses-rich-14.js
  courses-rich-15.js
  courses-rich-16.js
  courses-rich-17.js
  courses-rich-18.js
  courses-rich-19.js
  plan-meta.js deferred-i18n.js deferred-regplan.js
)
missing=0
for f in "${FILES[@]}"; do
  if [ ! -f "$SRC/$f" ]; then echo "MISSING: $SRC/$f" >&2; missing=1; fi
done
if [ ! -d "$SRC/icons" ]; then echo "MISSING: $SRC/icons/" >&2; missing=1; fi
if [ "$missing" -ne 0 ]; then
  echo "sync-www: source assets incomplete; aborting" >&2
  exit 1
fi
rm -rf "$WWW_DIR"
mkdir -p "$WWW_DIR/icons"
for f in "${FILES[@]}"; do cp "$SRC/$f" "$WWW_DIR/$f"; done
for i in icon-180.png icon-192.png icon-512.png icon-1024.png; do
  cp "$SRC/icons/$i" "$WWW_DIR/icons/$i"
done
echo "www/ refreshed from $SRC:"
ls "$WWW_DIR" "$WWW_DIR/icons"
md5sum "$WWW_DIR/index.html" 2>/dev/null || md5 "$WWW_DIR/index.html"
