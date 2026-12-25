"""Extract the map boundary and print the OSM box and the edges of the cells that hold it.

AREA selects the boundary: city (the default) is the City of London relation, a name such as 3-1 is a piece of the
big map, and the others are rectangles. The small ones are for testing."""

import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import shapely as s
from shapely.geometry import shape

import grid  # Sets up the conversion.
from cells import AREA as ABOUT, CELL, cell_of, edges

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
# The first and last cell of each piece of the big map, by its column and row. PIECES.md explains the grid.
PIECES = {f"{col}-{row}": ((7 * col, 6 * row), (7 * col + 6, min(6 * row + 5, 22)))
          for row in range(4) for col in range(5)}
# A piece builds this many cells more on every side, and does not write them.
MARGIN = 1
RELATION = "51800"
AREA = os.environ.get("AREA", "city")
if AREA not in AREAS | PIECES:
    sys.exit(f"AREA must be one of {', '.join(AREAS | PIECES)}")


if AREA in PIECES:
    name, (first, last) = "London", PIECES[AREA]
    box = edges(np.subtract(first, MARGIN), np.add(last, MARGIN))
else:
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
start, end = cell_of((x0 + .01, y1 - .01)), cell_of((x1 - .01, y0 + .01))
if AREA not in PIECES:
    first, last = start, end
# The corner of the build and the cells to write count from the origin of the map. A piece leaves the files of the
# others in place.
ABOUT.write_text(json.dumps({"name": name, "piece": AREA, "corner": np.multiply(start, CELL).tolist(),
                             "first": first, "last": last, "beside": list(PIECES) if AREA in PIECES else []}))

# Allow a margin for complete ways.
corners = "".join(f"{x} {y}\n" for x in (x0 - 500, x1 + 500) for y in (y0 - 500, y1 + 500))
corners = subprocess.check_output(["gdaltransform", "-s_srs", "EPSG:27700", "-t_srs", "EPSG:4326"],
                                  input=corners, text=True)
lon, lat = zip(*(map(float, row.split()[:2]) for row in corners.splitlines()))
print(min(lon), min(lat), max(lon), max(lat), sep=",", end=" ")
print(*edges(start, end))
