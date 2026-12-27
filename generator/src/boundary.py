"""Extract the map boundary and print the OSM box, the edges of the cells that hold it and its own edges.

AREA selects the boundary: city (the default) is the City of London relation, a name such as 3-1 is a piece of the
big map, and the others are rectangles. The small ones are for testing. AREA=530000,180000,600 is a square of 600 m
around a point in British National Grid."""

import json
import os
import re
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
# Central London up to the first pieces to its east. It has a margin only around the line that they share. Its last
# row of tiles reaches a little further south than central does.
CENTRE = 524978, 176789, 533618, 183509
RELATION = "51800"
AREA = os.environ.get("AREA", "city")
JOINED = [*PIECES, "centre"]
if square := re.fullmatch(r"(\d{6}),(\d{6}),(\d{3,5})", AREA):
    x, y, size = map(int, square.groups())
    AREA = f"{x}-{y}-{size}"
    AREAS[AREA] = f"E{x} N{y}", (x - size / 2, y - size / 2, x + size / 2, y + size / 2)
if AREA not in [*AREAS, *JOINED]:
    sys.exit("AREA must be a place such as 530000,180000,600, at least 100 m wide, or one of "
             + ", ".join([*AREAS, *JOINED]))


core = None
if AREA in PIECES:
    name, (first, last) = "London", PIECES[AREA]
    area = s.box(*edges(np.subtract(first, MARGIN), np.add(last, MARGIN)))
elif AREA == "centre":
    name, core = "London", CENTRE
    line, reach = CENTRE[2], MARGIN * CELL
    x0, y0, _, y1 = AREAS["central"][1]
    area = s.box(x0, y0, line, y1) | s.box(line - reach, CENTRE[1] - reach, line + reach, y1 + reach)
    first, last = cell_of((x0 + .01, y1 - .01)), cell_of((line - .01, CENTRE[1] + .01))
else:
    name, box = AREAS[AREA]
    area = box and s.box(*box)
Path("data/build").mkdir(parents=True, exist_ok=True)
if area:
    Path("data/build/area.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {}, "geometry": json.loads(s.to_geojson(area))}]}))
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
if AREA not in JOINED:
    first, last = start, end
# The corner of the build and the cells to write count from the origin of the map. Only what lies in the core is
# written. A piece leaves the files of the others in place.
ABOUT.write_text(json.dumps({"name": name, "piece": AREA, "corner": np.multiply(start, CELL).tolist(),
                             "first": first, "last": last, "core": core or edges(first, last),
                             "beside": JOINED if AREA in JOINED else []}))

# Allow a margin for complete ways.
corners = "".join(f"{x} {y}\n" for x in (x0 - 500, x1 + 500) for y in (y0 - 500, y1 + 500))
corners = subprocess.check_output(["gdaltransform", "-s_srs", "EPSG:27700", "-t_srs", "EPSG:4326"],
                                  input=corners, text=True)
lon, lat = zip(*(map(float, row.split()[:2]) for row in corners.splitlines()))
print(min(lon), min(lat), max(lon), max(lat), sep=",", end=" ")
print(*edges(start, end), x0, y0, x1, y1)
