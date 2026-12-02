#!/usr/bin/env bash
# Downloads the Sauce Labs "My Demo App" for Android (public demo e-commerce app).
set -euo pipefail
VERSION="${APP_VERSION:-2.3.0}"
BUILD="${APP_BUILD:-27}"
DEST="$(dirname "$0")/../apps/my-demo-app.apk"
mkdir -p "$(dirname "$DEST")"
curl -fsSL -o "$DEST" \
  "https://github.com/saucelabs/my-demo-app-android/releases/download/${VERSION}/mda-${VERSION}-${BUILD}.apk"
echo "Saved $(du -h "$DEST" | cut -f1) to $DEST"
