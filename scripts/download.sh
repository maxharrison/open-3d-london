#!/usr/bin/env bash
set -euo pipefail

mkdir -p data/raw
curl -fL --remove-on-error -o data/raw/london.osm.pbf \
  https://download.geofabrik.de/europe/united-kingdom/england/greater-london-latest.osm.pbf
bounds=$(uv run --locked generator/boundary.py)
read -r _ west south east north <<< "$bounds"
curl -fL --remove-on-error -o data/raw/dtm.tif \
  "https://environment.data.gov.uk/spatialdata/lidar-composite-digital-terrain-model-dtm-1m/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=13787b9a-26a4-4775-8523-806d13af58fc__Lidar_Composite_Elevation_DTM_1m&subset=E($west,$east)&subset=N($south,$north)&format=image/tiff"
# The first return surface includes roofs. generator/heights.py compares it with mapped building heights.
mkdir -p data/raw/lidar-dsm
curl -fL --remove-on-error -o data/raw/lidar-dsm/dsm.tif \
  "https://environment.data.gov.uk/spatialdata/lidar-composite-digital-surface-model-first-return-dsm-1m/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=df4e3ec3-315e-48aa-aaaf-b5ae74d7b2bb__Lidar_Composite_Elevation_FZ_DSM_1m&subset=E($west,$east)&subset=N($south,$north)&format=image/tiff"
