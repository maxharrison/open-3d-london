#!/usr/bin/env bash
set -euo pipefail

mkdir -p out
# Relation 51800 is the City of London administrative boundary.
osmium getid -r data/london.osm.pbf r51800 -O -o data/city.osm.pbf
ogr2ogr -overwrite -t_srs EPSG:27700 data/city.gpkg data/city.osm.pbf \
  multipolygons -where "osm_id = '51800'" -nln city

gdalwarp -overwrite -cutline data/city.gpkg -crop_to_cutline -tr 1 1 -tap \
  -dstnodata -9999 data/dtm.tif out/terrain.tif

# Keep complete ways until we clip them to the City in British National Grid.
osmium extract -b -0.12,51.50,-0.068,51.527 data/london.osm.pbf -O -o data/centre.osm.pbf
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst data/city.gpkg \
  /vsistdout/ data/centre.osm.pbf lines -where "highway IS NOT NULL" > data/ways.geojson
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst data/city.gpkg \
  /vsistdout/ data/centre.osm.pbf multipolygons \
  -where "other_tags LIKE '%highway%' OR place = 'square'" > data/areas.geojson
ogr2ogr -overwrite -nlt MULTILINESTRING out/roads.gpkg data/ways.geojson -nln roads -select osm_id,name,highway \
  -where "highway IN ('trunk','trunk_link','primary','primary_link','secondary','secondary_link',
    'tertiary','tertiary_link','residential','unclassified','living_street','service','pedestrian')"

ogr2ogr -f GeoJSON /vsistdout/ out/roads.gpkg | python3 scripts/smooth.py
gdaldem hillshade data/display.tif data/shade.tif -compute_edges
python3 scripts/streets.py > data/streets.geojsonl
ogr2ogr -overwrite -s_srs EPSG:27700 -t_srs EPSG:27700 -nlt MULTIPOLYGON \
  -clipdst data/city.gpkg out/streets.gpkg data/streets.geojsonl -nln streets

# Embed the terrain, road texture and renderer so the viewer works over file://.
gdal_translate -of ENVI -ot Float32 -outsize 720 450 -r average data/display.tif data/heights.bin
{
  cat viewer.html
  echo '<script>/*'
  cat "$THREE/LICENSE"
  echo '*/'
  cat "$THREE/build/three.min.js" "$THREE/examples/js/controls/OrbitControls.js"
  echo
  printf 'showMap("'
  base64 < data/heights.bin | tr -d '\n'
  printf '", "data:image/png;base64,'
  base64 < out/map.png | tr -d '\n'
  echo '")</script>'
} > out/map.html
