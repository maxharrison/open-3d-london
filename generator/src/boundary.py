"""Extract the map boundary and print the OSM box, the LiDAR limits and the edges of the cells that hold it.

AREA selects the boundary: city (the default) is the City of London relation, and
the others are rectangles. The small ones are for testing."""

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import shapely as s
from shapely.geometry import shape

import grid  # Sets up the conversion.
from cells import CELL, ORIGIN, cell_of

# Names and rectangles in British National Grid.
AREAS = {
    "city": ("City of London", None),
    # Holds every station in TfL fare zone 1 with a 300 m margin.
    "central": ("Central London", (524978, 176964, 534257, 183509)),
    "bank": ("Bank", (532400, 180850, 533000, 181400)),
    "tower-bridge": ("Tower Bridge", (533400, 179950, 533900, 180650)),
    "westway": ("Westway", (525200, 181500, 525900, 181950)),
    "viaduct": ("Borough railway viaduct", (532300, 179950, 532900, 180400)),
    "terrace": ("Kennington terraces", (530750, 177250, 531250, 177650)),
    "pimlico": ("Pimlico", (529000, 178150, 529500, 178650)),
    "park": ("St James's Park", (529200, 179580, 529960, 180200)),
    "embankment": ("Westminster and the Embankment", (530200, 179500, 530700, 180100)),
}
RELATION = "51800"
AREA = os.environ.get("AREA", "city")
if AREA not in AREAS:
    sys.exit(f"AREA must be one of {', '.join(AREAS)}")

name, box = AREAS[AREA]
Path("data/build").mkdir(parents=True, exist_ok=True)
if box:
    Path("data/build/area.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {}, "geometry": json.loads(s.to_geojson(s.box(*box)))}]}))
    subprocess.run(["ogr2ogr", "-overwrite", "-a_srs", "EPSG:27700", "data/build/city.gpkg",
                    "data/build/area.geojson", "-nln", "city"], check=True, stdout=sys.stderr)
else:
    subprocess.run(["osmium", "getid", "-r", "data/raw/london.osm.pbf", f"r{RELATION}",
                    "-O", "-o", "data/build/city.osm.pbf"], check=True, stdout=sys.stderr)
    subprocess.run(["ogr2ogr", "-overwrite", "-t_srs", "EPSG:27700", "data/build/city.gpkg",
                    "data/build/city.osm.pbf", "multipolygons", "-where", f"osm_id = '{RELATION}'",
                    "-nln", "city"], check=True, stdout=sys.stderr)
geojson = subprocess.check_output(["ogr2ogr", "-f", "GeoJSON", "/vsistdout/", "data/build/city.gpkg"])
city = shape(json.loads(geojson)["features"][0]["geometry"])

x0, y0, x1, y1 = city.bounds
# The build works on whole cells.
first, last = cell_of((x0 + .01, y1 - .01)), cell_of((x1 - .01, y0 + .01))
west, north = ORIGIN + np.multiply(first, CELL) * [1, -1]
east, south = ORIGIN + np.add(last, 1) * CELL * [1, -1]
Path("data/build/area.json").write_text(json.dumps({"name": name, "piece": AREA}))

# Allow a margin for complete ways and round the terrain request to whole metres.
corners = "".join(f"{x} {y}\n" for x in (x0 - 500, x1 + 500) for y in (y0 - 500, y1 + 500))
corners = subprocess.check_output(["gdaltransform", "-s_srs", "EPSG:27700", "-t_srs", "EPSG:4326"],
                                  input=corners, text=True)
lon, lat = zip(*(map(float, row.split()[:2]) for row in corners.splitlines()))
print(min(lon), min(lat), max(lon), max(lat), sep=",", end=" ")
print(math.floor(x0) - 10, math.floor(y0) - 10, math.ceil(x1) + 10, math.ceil(y1) + 10, end=" ")
print(west, south, east, north)
