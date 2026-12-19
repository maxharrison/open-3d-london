"""Extract the City boundary and print the OSM box and LiDAR limits."""

import json
import math
import subprocess
import sys
from pathlib import Path

from rasterio.warp import transform_bounds
from shapely.geometry import shape

RELATION = "51800"

Path("data/build").mkdir(parents=True, exist_ok=True)
subprocess.run(["osmium", "getid", "-r", "data/raw/london.osm.pbf", f"r{RELATION}",
                "-O", "-o", "data/build/city.osm.pbf"], check=True, stdout=sys.stderr)
subprocess.run(["ogr2ogr", "-overwrite", "-t_srs", "EPSG:27700", "data/build/city.gpkg",
                "data/build/city.osm.pbf", "multipolygons", "-where", f"osm_id = '{RELATION}'",
                "-nln", "city"], check=True, stdout=sys.stderr)
geojson = subprocess.check_output(["ogr2ogr", "-f", "GeoJSON", "/vsistdout/", "data/build/city.gpkg"])
city = shape(json.loads(geojson)["features"][0]["geometry"])

# Allow a margin for complete ways and round the terrain request to whole metres.
x0, y0, x1, y1 = city.bounds
box = transform_bounds(27700, 4326, x0 - 500, y0 - 500, x1 + 500, y1 + 500)
print(",".join(map(str, box)), math.floor(x0) - 10, math.floor(y0) - 10, math.ceil(x1) + 10, math.ceil(y1) + 10)
