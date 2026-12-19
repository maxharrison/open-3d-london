#!/usr/bin/env bash
set -euo pipefail

mkdir -p data/materials
for material in clean_asphalt concrete_pavement_02 brown_mud_dry grass_ground gravel_ground_01 square_cobblestone; do
  for channel in diff nor_gl arm; do
    file="${material}_${channel}_1k.jpg"
    if [[ ! -s data/materials/$file ]]; then
      curl -fsSL --remove-on-error -o "data/materials/$file" \
        "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/$material/$file"
    fi
  done
done
