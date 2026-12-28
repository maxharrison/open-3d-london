#!/usr/bin/env bash
# Build a small area from a commit, or from the files as they are now, in a folder that every test uses again.
# ./scripts/try.sh AREA [COMMIT] [FOLDER], such as ./scripts/try.sh 530000,180000,600 HEAD~1 before
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD area=$1 commit=${2:-now} folder=$PWD/data/test/${3:-after}
# Each folder is a worktree of git, which takes the files of the last test away.
[[ -e $folder ]] || git worktree add --quiet --detach "$folder"
if [[ $commit == now ]]; then
  commit=$(git stash create) # The changed files as a commit, which moves nothing here.
fi
git -C "$folder" checkout --quiet --force --detach "${commit:-HEAD}"
mkdir -p "$folder/data"
for name in raw materials; do
  [[ -e $folder/data/$name ]] || ln -s "$root/data/$name" "$folder/data/$name"
done
cd "$folder"
AREA=$area ./scripts/build.sh
