"""Extract the map boundary and print the OSM box and LiDAR limits.

AREA selects the boundary: city (the default) is the City of London relation, and
central is a rectangle."""

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import shapely as s
from rasterio.warp import transform_bounds
from shapely.geometry import shape

AREAS = {"city": "City of London", "central": "Central London"}
# British National Grid. Holds every station in TfL fare zone 1 with a 300 m margin.
CENTRAL = s.box(524978, 176964, 534257, 183509)
RELATION = "51800"
AREA = os.environ.get("AREA", "city")
if AREA not in AREAS:
    sys.exit(f"AREA must be one of {', '.join(AREAS)}")

Path("data/build").mkdir(parents=True, exist_ok=True)
if AREA == "central":
    Path("data/build/area.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {}, "geometry": json.loads(s.to_geojson(CENTRAL))}]}))
    subprocess.run(["ogr2ogr", "-overwrite", "-a_srs", "EPSG:27700", "data/build/city.gpkg",
                    "data/build/area.geojson", "-nln", "city"], check=True, stdout=sys.stderr)
else:
    subprocess.run(["osmium", "getid", "-r", "data/raw/london.osm.pbf", f"r{RELATION}",
                    "-O", "-o", "data/build/city.osm.pbf"], check=True, stdout=sys.stderr)
    subprocess.run(["ogr2ogr", "-overwrite", "-t_srs", "EPSG:27700", "data/build/city.gpkg",
                    "data/build/city.osm.pbf", "multipolygons", "-where", f"osm_id = '{RELATION}'",
                    "-nln", "city"], check=True, stdout=sys.stderr)
Path("data/build/area.json").write_text(json.dumps({"name": AREAS[AREA]}))
geojson = subprocess.check_output(["ogr2ogr", "-f", "GeoJSON", "/vsistdout/", "data/build/city.gpkg"])
city = shape(json.loads(geojson)["features"][0]["geometry"])

# Allow a margin for complete ways and round the terrain request to whole metres.
x0, y0, x1, y1 = city.bounds
box = transform_bounds(27700, 4326, x0 - 500, y0 - 500, x1 + 500, y1 + 500)
print(",".join(map(str, box)), math.floor(x0) - 10, math.floor(y0) - 10, math.ceil(x1) + 10, math.ceil(y1) + 10)
