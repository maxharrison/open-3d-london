#!/usr/bin/env bash
# Build a page for some finished tiles, to look at or to check: ./scripts/page.sh TILES FOLDER [COMMIT]
# The page comes from COMMIT, or from HEAD. Open FOLDER/out/map.html.
set -euo pipefail
root=$PWD tiles=$(cd "$1" && pwd) folder=$2 commit=${3:-HEAD}

mkdir -p "$folder/out" "$folder/data/build"
git archive "$commit" | tar -x -C "$folder"
for name in raw materials; do ln -sfn "$root/data/$name" "$folder/data/$name"; done
cp -R "$tiles" "$folder/out/tiles"
cd "$folder"
./scripts/viewer.sh
