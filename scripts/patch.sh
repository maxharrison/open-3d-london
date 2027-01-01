#!/usr/bin/env bash
# Put places into a finished map, one after the other, each on the result of the last:
# ./scripts/patch.sh MAP NEW PLACE...
# MAP holds tiles/ and built.json. NEW gets a folder for each place, and the last one is the new map. Run it again to go
# on after a stop. A file HOLD in NEW makes it wait before the next place. generator/PATCHING.md has the whole way.
set -euo pipefail

map=$1 new=$2 number=0
shift 2
mkdir -p "$new"
for place in "$@"; do
  number=$((number + 1))
  target=$new/$(printf %02d "$number")-$place
  if [[ ! -e $target/done ]]; then
    while [[ -e $new/HOLD ]]; do sleep 5; done
    # What a stopped run left behind stays for a look.
    [[ ! -e $target ]] || mv "$target" "$new/stopped-$(date +%s)-$place"
    if ! uv run --locked generator/src/patch.py "$place" "$map" "$target" --ground > "$new/$place.log" 2>&1; then
      echo "$place STOPPED at $(date +%T)"
      tail -3 "$new/$place.log"
      exit 1
    fi
    touch "$target/done"
    echo "$place done at $(date +%T)"
  fi
  map=$target
done
echo "The new map is $map"
