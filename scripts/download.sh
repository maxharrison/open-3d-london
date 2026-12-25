#!/usr/bin/env bash
set -euo pipefail

mkdir -p data/raw
./scripts/grid.sh
# The pieces of the big map all need the same extract, so a piece keeps the one that is there.
if [[ ${AREA:-city} != ?-? || ! -s data/raw/london.osm.pbf ]]; then
  curl -fL --remove-on-error -o data/raw/london.osm.pbf \
    https://download.geofabrik.de/europe/united-kingdom/england/greater-london-latest.osm.pbf
fi
bounds=$(uv run --locked generator/src/boundary.py)
read -r _ west south east north _ <<< "$bounds"
# The LiDAR service returns at most 50 MB per request, so fetch 3 km squares. Areas share them, so they stay.
mkdir -p data/raw/lidar-tiles
lidar() {
  local x y tile
  for ((x = west / 3000 * 3000; x < east; x += 3000)); do
    for ((y = south / 3000 * 3000; y < north; y += 3000)); do
      tile="data/raw/lidar-tiles/$1_${x}_${y}.tif"
      # The service times out now and then. Retry, and keep squares from an interrupted run.
      [[ -s $tile ]] || curl -fsSL --retry 5 --retry-all-errors --remove-on-error -o "$tile" \
        "https://environment.data.gov.uk/spatialdata/$3/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=$2&subset=E($x,$((x + 3000)))&subset=N($y,$((y + 3000)))&format=image/tiff"
    done
  done
}
lidar dtm 13787b9a-26a4-4775-8523-806d13af58fc__Lidar_Composite_Elevation_DTM_1m \
  lidar-composite-digital-terrain-model-dtm-1m
# The first return surface includes roofs. generator/src/heights.py compares it with mapped building heights.
lidar dsm df4e3ec3-315e-48aa-aaaf-b5ae74d7b2bb__Lidar_Composite_Elevation_FZ_DSM_1m \
  lidar-composite-digital-surface-model-first-return-dsm-1m
