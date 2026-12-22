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

# Building scans use half the ground resolution. Only walls need normal maps.
building_scan() {
  local file="${1}_${2}"
  if [[ ! -s data/materials/${file}_512.jpg ]]; then
    curl -fsSL --remove-on-error -o "data/materials/$file.jpg" \
      "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/$1/${file}_1k.jpg"
    gdal_translate -q -of JPEG -co QUALITY=92 -outsize 512 512 -r average \
      "data/materials/$file.jpg" "data/materials/${file}_512.jpg"
  fi
}
# Plaster borrows the concrete relief, keeping the building shader within 16 texture units.
for material in brick_wall_09 sandstone_blocks_08 concrete_wall_004; do
  building_scan "$material" diff
  building_scan "$material" nor_gl
done
building_scan grey_plaster_02 diff
for material in gravel_stones bitumen roof_slates_02 clay_roof_tiles_02; do
  building_scan "$material" diff
done
