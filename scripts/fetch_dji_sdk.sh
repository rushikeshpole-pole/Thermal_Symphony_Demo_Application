#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="$ROOT/vendor/dji"
ZIP="$DEST/dji_thermal_sdk_v1.8_20250829.zip"
URL="https://terra-1-g.djicdn.com/2640963bcd8e45c0a4f0cb9829739d6b/TSDK/v1.8(16.1)/dji_thermal_sdk_v1.8_20250829.zip"

mkdir -p "$DEST"

if [ ! -f "$ZIP" ]; then
  curl -L "$URL" -o "$ZIP"
fi

unzip -o "$ZIP" -d "$DEST"
chmod +x "$DEST"/utility/bin/linux/release_x64/dji_irp \
  "$DEST"/utility/bin/linux/release_x64/dji_ircm \
  "$DEST"/utility/bin/linux/release_x64/dji_irp_omp

echo "DJI Thermal SDK prepared under $DEST"

