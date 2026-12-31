#!/usr/bin/env bash
# Run after checking a complete local build. Keep the live map during the switch.
set -euo pipefail
current=$(cat viewer/map-version.txt)
test -s "out/maps/$current/tiles/index.js" || {
  echo "Restore the current map under out/maps/$current before publishing." >&2
  exit 1
}
uv run --locked viewer/site.py
maps=(out/site/v-*)
next=$(basename "${maps[0]}")
test -s "out/site/$next/tiles/index.js"
if [[ $current == "$next" ]]; then
  echo "Already serving $current"
  exit 0
fi

# Only the current and candidate asset directories belong in this deployment.
for folder in out/maps/v-*; do
  if [[ $folder != "out/maps/$current" && $folder != "out/maps/$next" ]]; then
    echo "Move $folder outside out/maps before publishing." >&2
    exit 1
  fi
done
# Use an independent copy so a local patch cannot change an older release.
cp -Rc "out/site/$next" out/maps/
cp viewer/map-headers out/maps/_headers
npx --yes wrangler@4.177.0 deploy --config viewer/wrangler.maps.jsonc
curl -fsS --retry 5 --retry-all-errors "https://open-3d-london.maxharrison.me/$next/tiles/index.js" |
  cmp - "out/maps/$next/tiles/index.js"
echo "$next" > viewer/map-version.txt
