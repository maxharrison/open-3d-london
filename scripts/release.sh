#!/usr/bin/env bash
# Finish a patched map and collect what differs from the live one: ./scripts/release.sh MAP LIVE NEW
# MAP is the last folder of patch.sh and LIVE the map that visitors have, both with tiles/ and built.json. NEW gets the
# whole map in out/ and the files to upload in changed/.
set -euo pipefail
root=$PWD map=$(cd "$1" && pwd) live=$(cd "$2" && pwd) new=$3

mkdir -p "$new/out" "$new/data/build"
new=$(cd "$new" && pwd)
[[ ! -e $new/out/tiles ]] || { echo "$new is in use. Name a new folder."; exit 1; }
cp -R "$map/tiles" "$map/built.json" "$new/out/"
ln -sfn "$root/data/raw" "$new/data/raw"
ln -sfn "$root/overrides" "$new/overrides"
sed '/^closed_ways_are_polygons=/s/$/,building:part,area:highway,man_made=tower,man_made=chimney,man_made=obelisk,man_made=column,man_made=bridge,man_made=pier/' \
  "$(gdal-config --datadir)/osmconf.ini" > "$new/data/build/osmconf.ini"
export PROJ_USER_WRITABLE_DIRECTORY="$root/data/raw/proj" PROJ_ONLY_BEST_DEFAULT=YES
run() {
  (cd "$new" && uv run --project "$root" --locked "$root/generator/src/$1" "${@:2}")
}
# These five read the finished tiles, so they come last. A patch does not write them.
run lines.py data/raw/london.osm.pbf
run surface.py data/raw/london.osm.pbf
run search.py data/raw/london.osm.pbf --all
run packs.py
run shops.py data/raw/london.osm.pbf --all
run release.py "$live" "$new/out" "$new/changed"
