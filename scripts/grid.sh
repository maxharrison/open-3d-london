#!/usr/bin/env bash
set -euo pipefail

# The Ordnance Survey's OSTN15 grid. Without it, GDAL puts OSM about 1.8 m away from the LiDAR.
grid=data/raw/proj/uk_os_OSTN15_NTv2_OSGBtoETRS.tif
mkdir -p data/raw/proj
if [[ ! -s $grid ]]; then
  curl -fsSL --remove-on-error -o "$grid" https://cdn.proj.org/uk_os_OSTN15_NTv2_OSGBtoETRS.tif ||
    { echo "Could not download the OSTN15 grid that coordinates need. Check the connection and run this again." >&2; exit 1; }
fi
sha256sum --check --quiet <<< "5d6ed64d2119952c4c559fa1fccbc594b6520fc3ec3ef2fc10be13202c4384fa  $grid" ||
  { echo "$grid is damaged. Delete it and run this again." >&2; exit 1; }
