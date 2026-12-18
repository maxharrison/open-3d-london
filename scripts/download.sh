#!/usr/bin/env bash
set -euo pipefail

mkdir -p data
curl -fL --remove-on-error -o data/dtm.tif \
  'https://environment.data.gov.uk/spatialdata/lidar-composite-digital-terrain-model-dtm-1m/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=13787b9a-26a4-4775-8523-806d13af58fc__Lidar_Composite_Elevation_DTM_1m&subset=E(530500,534000)&subset=N(180000,182500)&format=image/tiff'
curl -fL --remove-on-error -o data/london.osm.pbf \
  https://download.geofabrik.de/europe/united-kingdom/england/greater-london-latest.osm.pbf
