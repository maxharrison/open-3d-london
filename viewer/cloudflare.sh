#!/usr/bin/env bash
# Workers Builds runs this at the repository root, without the Mac's out/ or data/.
set -euo pipefail

version=$(cat viewer/map-version.txt)
[[ $version =~ ^v-[0-9a-f]{10}$ ]]
# Refuse to retire the combined site until the map Worker is serving this version.
curl -fsS --retry 3 -D - -o /dev/null "https://open-3d-london.maxharrison.me/$version/tiles/index.js" |
  tr -d '\r' | grep -ix 'x-london-map: static'

# The packages of the Worker, exactly as in the lock file. Wrangler bundles them in the deploy command.
npm ci --prefix viewer/server --omit=dev --ignore-scripts --no-audit --no-fund
three=$(node -p "JSON.parse(require('fs').readFileSync('flake.lock')).nodes.three.locked.url")
npm install --prefix data/build/tools --no-save --no-package-lock esbuild@0.27.2 "$three"
export PATH="$PWD/data/build/tools/node_modules/.bin:$PATH"
export THREE="$PWD/data/build/tools/node_modules/three"
python3 viewer/build.py --page-only
python3 viewer/site.py --page-only
