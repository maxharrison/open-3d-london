#!/usr/bin/env bash
set -euo pipefail

mkdir -p out data/build/osm
./scripts/grid.sh
# Fail instead of falling back to a rougher conversion.
export PROJ_USER_WRITABLE_DIRECTORY="$PWD/data/raw/proj" PROJ_ONLY_BEST_DEFAULT=YES
bounds=$(uv run --locked generator/src/boundary.py)
read -r osm_bounds west south east north box <<< "$bounds"
cells="$west $south $east $north"

# Cut the two surveys to the area, from the squares that download.sh keeps and from whole files in data/raw.
shopt -s nullglob
survey() {
  gdalbuildvrt -q -overwrite "data/build/$1.vrt" "${@:2}"
  gdalwarp -q -overwrite -te $cells -tr 1 1 -dstnodata -9999 "data/build/$1.vrt" "data/build/$1.tif"
}
survey dtm data/raw/dtm*.tif data/raw/lidar-tiles/dtm_*.tif
survey dsm data/raw/lidar-dsm/dsm*.tif data/raw/lidar-tiles/dsm_*.tif

gdalwarp -overwrite -cutline data/build/city.gpkg -te $cells -tr 1 1 \
  -dstnodata -9999 data/build/dtm.tif out/terrain.tif

# The Thames multipolygons extend beyond the street extract. Assemble them first.
osmium tags-filter data/raw/london.osm.pbf wr/water=river -O -o data/build/river.osm.pbf
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/river.osm.pbf multipolygons -where "natural = 'water'" > data/build/osm/river.geojson

# Keep complete ways until we clip them to the City in British National Grid.
# An estate or a park that only touches the area has to be whole, or it is lost.
osmium extract -s smart -b "$osm_bounds" data/raw/london.osm.pbf -O -o data/build/centre.osm.pbf
# GDAL otherwise treats closed ways tagged only building:part, area:highway or a tall man_made structure as lines.
sed '/^closed_ways_are_polygons=/s/$/,building:part,area:highway,man_made=tower,man_made=chimney,man_made=obelisk,man_made=column,man_made=bridge,man_made=pier/' \
  "$(gdal-config --datadir)/osmconf.ini" > data/build/osmconf.ini
# Monuments and towers mapped without building=* are drawn like buildings when they have a height.
ogr2ogr -f GeoJSON -oo CONFIG_FILE=data/build/osmconf.ini -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf multipolygons \
  -where "building IS NOT NULL OR other_tags LIKE '%\"building:part\"%'
    OR ((man_made IN ('tower','chimney','obelisk','column') OR historic IN ('monument','memorial'))
      AND (other_tags LIKE '%\"height\"%' OR other_tags LIKE '%\"building:levels\"%'))" > data/build/osm/buildings.geojson
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf points -where "other_tags LIKE '%natural%tree%'" > data/build/osm/trees.geojson
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf lines -where "other_tags LIKE '%\"natural\":\"tree_row\"%'" > data/build/tree_rows.geojson
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf lines -where "highway IS NOT NULL" > data/build/osm/ways.geojson
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf lines -where "barrier = 'kerb'" > data/build/osm/kerbs.geojson
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf points -where "barrier = 'kerb'" > data/build/kerb_points.geojson
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf lines \
  -where "railway IN ('rail','light_rail','subway','narrow_gauge')" > data/build/rails.geojson
ogr2ogr -f GeoJSON -oo CONFIG_FILE=data/build/osmconf.ini -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf multipolygons \
  -where "other_tags LIKE '%\"railway\":\"platform\"%'" > data/build/platforms.geojson
ogr2ogr -f GeoJSON -oo CONFIG_FILE=data/build/osmconf.ini -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf lines -where "railway = 'platform'" > data/build/platform_lines.geojson
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf points \
  -where "highway IN ('give_way','stop') OR other_tags LIKE '%\"cycleway\":\"asl\"%'" > data/build/stop_points.geojson
ogr2ogr -f GeoJSON -oo CONFIG_FILE=data/build/osmconf.ini -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf multipolygons \
  -where "building IS NULL AND (other_tags LIKE '%highway%' OR place = 'square'
    OR landuse IN ('grass','construction','flowerbed','recreation_ground','cemetery','meadow','village_green',
      'playing_fields','farmland','greenfield','orchard','allotments','forest')
    OR natural IN ('water','scrub','wetland','beach','shingle','mud','wood','grassland','heath','sand')
    OR leisure IN ('garden','park','outdoor_seating','common','golf_course','nature_reserve','dog_park','pitch')
    OR amenity IN ('courtyard','fountain','grave_yard','parking')
    OR other_tags LIKE '%\"waterway\":\"dock\"%' OR other_tags LIKE '%landcover%' OR other_tags LIKE '%surface%')" > data/build/osm/areas.geojson

ogr2ogr -f GeoJSON -oo CONFIG_FILE=data/build/osmconf.ini -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf multipolygons -where "man_made = 'bridge' OR building = 'bridge'" > data/build/bridges.geojson
ogr2ogr -f GeoJSON -oo CONFIG_FILE=data/build/osmconf.ini -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf multipolygons -where "man_made = 'pier'" > data/build/piers.geojson
ogr2ogr -f GeoJSON -oo CONFIG_FILE=data/build/osmconf.ini -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf lines \
  -where "man_made = 'pier' OR (highway IS NULL AND (other_tags LIKE '%\"leisure\":\"slipway\"%' OR waterway = 'slipway'))" \
  > data/build/pier_lines.geojson
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf points -where "other_tags LIKE '%\"entrance\"%'" > data/build/entrances.geojson
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf lines -where "other_tags LIKE '%\"aeroway\"%'" > data/build/airfield_lines.geojson
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf points -where "other_tags LIKE '%\"aeroway\"%'" > data/build/airfield_points.geojson
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf multipolygons -where "aeroway IN ('aerodrome','apron')" > data/build/airfield_areas.geojson
# Whether open ground that nobody mapped is a lawn depends on the use of the land.
ogr2ogr -f GeoJSON -oo CONFIG_FILE=data/build/osmconf.ini -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf multipolygons \
  -where "building IS NULL AND (landuse IS NOT NULL OR natural IS NOT NULL OR leisure IS NOT NULL OR amenity IS NOT NULL
    OR aeroway IS NOT NULL OR tourism IS NOT NULL OR man_made IS NOT NULL)" > data/build/zones.geojson
# What goes on inside a building decides its type.
ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf points \
  -where "other_tags LIKE '%\"shop\"%' OR other_tags LIKE '%\"amenity\"%'" > data/build/use_points.geojson
ogr2ogr -f GeoJSON -oo CONFIG_FILE=data/build/osmconf.ini -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 -clipdst $box \
  /vsistdout/ data/build/centre.osm.pbf multipolygons \
  -where "building IS NULL AND (shop IS NOT NULL OR amenity IS NOT NULL OR landuse = 'residential')" > data/build/use_areas.geojson

uv run --locked generator/src/trim.py

# Apply reviewed edits before both GIS export and terrain generation.
uv run --locked generator/src/overrides.py
uv run --locked generator/src/underpasses.py
roads=(-select osm_id,name,highway
  -where "highway IN ('motorway','motorway_link','trunk','trunk_link','primary','primary_link','secondary','secondary_link',
    'tertiary','tertiary_link','residential','unclassified','living_street','service','pedestrian')")
# Without any way, the layer has no fields to ask for.
grep -q '"highway"' data/build/ways.geojson || roads=()
ogr2ogr -overwrite -nlt MULTILINESTRING out/roads.gpkg data/build/ways.geojson -nln roads ${roads[@]+"${roads[@]}"}

uv run --locked generator/src/yards.py
ogr2ogr -f GeoJSON /vsistdout/ out/roads.gpkg | uv run --locked generator/src/smooth.py
gdaldem hillshade data/build/display.tif data/build/shade.tif -compute_edges
# The direction of each street, from the whole extract, so that it does not depend on the area.
if [[ ! data/raw/turned.json -nt data/raw/london.osm.pbf ]]; then
  osmium tags-filter data/raw/london.osm.pbf w/highway -O -o data/build/roads.osm.pbf
  ogr2ogr -f GeoJSON -oo TAGS_FORMAT=JSON -t_srs EPSG:27700 /vsistdout/ data/build/roads.osm.pbf lines \
    -where "highway IS NOT NULL" | uv run --locked generator/src/profiles.py
fi
uv run --locked generator/src/streets.py > data/build/streets.geojsonl
uv run --locked generator/src/join.py
uv run --locked generator/src/names.py
uv run --locked generator/src/packs.py
uv run --locked generator/src/shops.py
uv run --locked generator/src/search.py
uv run --locked generator/src/furniture.py
uv run --locked generator/src/tracks.py
uv run --locked generator/src/lines.py
uv run --locked generator/src/surface.py
# A tiny area can have no streets at all, and then there is no layer to write.
rm -f out/streets.gpkg
if [[ -s data/build/streets.geojsonl ]]; then
  ogr2ogr -overwrite -s_srs EPSG:27700 -t_srs EPSG:27700 -nlt MULTIPOLYGON \
    -clipdst data/build/city.gpkg out/streets.gpkg data/build/streets.geojsonl -nln streets
fi

./scripts/viewer.sh
