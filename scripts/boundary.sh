# Shared by download.sh and build.sh. OSM relation 51800 is the City of London.
relation=51800
mkdir -p data/build
osmium getid -r data/raw/london.osm.pbf "r$relation" -O -o data/build/city.osm.pbf
ogr2ogr -overwrite -t_srs EPSG:27700 data/build/city.gpkg data/build/city.osm.pbf \
  multipolygons -where "osm_id = '$relation'" -nln city

# Allow a margin for complete ways and round the terrain request to whole metres.
bounds=$(ogr2ogr -f GeoJSON /vsistdout/ data/build/city.gpkg | uv run --locked python -c '
import json, math, sys
from rasterio.warp import transform_bounds
from shapely.geometry import shape
city = shape(json.load(sys.stdin)["features"][0]["geometry"])
x0, y0, x1, y1 = city.bounds
box = transform_bounds(27700, 4326, x0-500, y0-500, x1+500, y1+500)
print(",".join(map(str, box)), math.floor(x0)-10, math.floor(y0)-10, math.ceil(x1)+10, math.ceil(y1)+10)
')
read -r osm_bounds west south east north <<< "$bounds"
