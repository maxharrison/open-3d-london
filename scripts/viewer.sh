#!/usr/bin/env bash
set -euo pipefail

# Embed the scans as data URLs so WebGL can read them over file://.
./scripts/materials.sh
{
  cat viewer.html
  echo '<script>/*'
  cat "$THREE/LICENSE"
  echo '*/'
  cat "$THREE/build/three.min.js" "$THREE/examples/js/controls/OrbitControls.js"
  echo
  cat viewer-layers.js
  echo 'const scans = {'
  printf 'guide:"data:image/png;base64,'
  base64 < data/build/street-guide.png | tr -d '\n'
  echo '",'
  for file in data/materials/*_1k.jpg; do
    name=${file##*/}
    printf '"%s":"data:image/jpeg;base64,' "${name%_1k.jpg}"
    base64 < "$file" | tr -d '\n'
    echo '",'
  done
  echo '};</script><script src="tiles/index.js"></script>'
} > out/map.html
