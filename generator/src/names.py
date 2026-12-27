"""Write the names of the streets, squares and parks in each cell, for the page to show where somebody is.

They come straight from an OSM extract, so that they can be added to finished tiles. PIECES.md describes the files.
Give another extract as the first argument, and --all to write the cells of every piece in index.js."""

import argparse
import json
import subprocess
from collections import defaultdict

import numpy as np
import shapely as s

import grid  # Sets up the conversion.
from cells import CELL, ORIGIN, OUT, index, save
from profiles import PATHS, ROADS, way_width

ROAD, WALK, SQUARE, PARK = range(4)
# A file has what lies this far beyond the edge of its cell, in metres. Lines and areas are simplified by this much.
BEYOND = 20
LINE, AREA = 1, 3
PARKS = {"leisure": ("park", "garden", "common", "nature_reserve", "golf_course", "recreation_ground"),
         "landuse": ("recreation_ground", "cemetery", "village_green"), "natural": ("heath", "wood")}


def read(extract, layer, where):
    """The tags and shapes of a layer of an extract, in British National Grid."""
    text = subprocess.check_output(
        ["ogr2ogr", "-f", "GeoJSON", "-oo", "CONFIG_FILE=data/build/osmconf.ini", "-oo", "TAGS_FORMAT=JSON",
         "-t_srs", "EPSG:27700", "/vsistdout/", extract, layer, "-where", where])
    for feature in json.loads(text)["features"]:
        tags = feature["properties"]
        yield tags.get("other_tags", {}) | tags, s.geometry.shape(feature["geometry"])


def level(tags):
    """The layer of a way: 0 on the ground, more on a bridge and less in a tunnel."""
    layer = tags.get("layer", "0")
    layer = int(layer) if layer.lstrip("-").isdigit() else 0
    if tags.get("tunnel", "no") not in ("no", "building_passage", "covered", "passage"):
        return min(layer, -1)
    return max(layer, int(tags.get("bridge", "no") != "no"))


def named(extract):
    """Everything with a name, as (name, kind, half its width, level) and its shape."""
    for tags, line in read(extract, "lines", "highway IS NOT NULL"):
        road = tags["highway"].removesuffix("_link")
        kind = ROAD if road in ROADS else WALK if road in PATHS or road in ("track", "bridleway") else None
        # A road without a name has a number, such as A4. On a path that is the number of a cycle route.
        name = tags.get("name") or kind == ROAD and tags.get("ref", "").split(";")[0]
        if kind is not None and name and tags.get("indoor", "no") == "no":
            yield (name, kind, round((way_width(tags) or 3) / 2, 1), level(tags)), line
    for tags, area in read(extract, "multipolygons", "name IS NOT NULL AND building IS NULL"):
        square = tags.get("place") == "square" or tags.get("highway") in ("pedestrian", "footway")
        if square or any(tags.get(key) in values for key, values in PARKS.items()):
            yield (tags["name"], SQUARE if square else PARK, 0, level(tags)), area.buffer(0)


def steps(points, corner):
    """Whole metres from the corner of the cell to the first point, and then from each point to the next."""
    points = np.rint((points - corner) * [1, -1]).astype(int)
    points = points[np.r_[True, (np.diff(points, axis=0) != 0).any(axis=1)]]
    return np.diff(points, axis=0, prepend=0).ravel().tolist()


def cell_names(cell, near):
    """The value for the file of one cell. near has what lies around it, by its name, kind, width and level."""
    corner = ORIGIN + np.multiply(cell, CELL) * [1, -1]
    box = s.box(corner[0], corner[1] - CELL, corner[0] + CELL, corner[1]).buffer(BEYOND, join_style="mitre")
    names, ways = {}, []
    for (name, kind, half, layer), shapes in sorted(near.items()):
        if kind in (ROAD, WALK):
            parts = s.get_parts(s.line_merge(s.union_all(s.intersection(shapes, box))))
            lines = [s.get_coordinates(line) for line in s.simplify(parts, LINE) if line.geom_type == "LineString"]
        else:
            parts = s.get_parts(s.simplify(s.intersection(s.union_all(shapes), box), AREA))
            lines = [s.get_coordinates(part.exterior)[:-1] for part in parts if part.geom_type == "Polygon"]
        for points in sorted(steps(line, corner) for line in lines):
            if len(points) >= (4 if kind in (ROAD, WALK) else 6):
                ways.append([names.setdefault(name, len(names)), kind, half, layer, points])
    return [list(names), ways]


def main(extract, every):
    found, everything = index(every), list(named(extract))
    keys, shapes = [key for key, _ in everything], [shape for _, shape in everything]
    tree = s.STRtree(shapes)
    sizes = []
    for col, row, piece, *_ in found["cells"]:
        corner = ORIGIN + np.multiply((col, row), CELL) * [1, -1]
        box = s.box(corner[0], corner[1] - CELL, corner[0] + CELL, corner[1])
        near = defaultdict(list)
        for i in np.sort(tree.query(box, predicate="dwithin", distance=BEYOND)):
            near[keys[i]].append(shapes[i])
        path = OUT / found["pieces"][piece] / f"names_{col}_{row}.js"
        value = json.dumps(cell_names((col, row), near), separators=(",", ":"), ensure_ascii=False)
        save(path, "names", value.encode())
        sizes.append(path.stat().st_size)
    print(f"{len(sizes)} files with names, {sum(sizes) / 1e6:.2f} MB, the largest {max(sizes) / 1e3:.0f} kB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extract", nargs="?", default="data/build/centre.osm.pbf")
    parser.add_argument("--all", action="store_true", help="write the cells of every piece")
    options = parser.parse_args()
    main(options.extract, options.all)
