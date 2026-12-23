"""Check the finished street tiles for shapes that cannot be real. Run it after scripts/build.sh."""

import base64
import gzip
import json
import re
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import shapely as s

TILES = Path("out/tiles")
ROADS = ("road", "paved_road", "sett_road", "bus_lane", "cycleway", "paved_cycleway")
PAINT = ("marking", "yellow_marking", "crossing")
WALKS = ("ground", "pavement", "asphalt_path", "plaza", "setts", "cobbles")


def merge_triangles(triangles):
    try:
        return s.coverage_union_all(triangles)
    except s.errors.GEOSException:
        # Rounding to centimetres can make thin triangles overlap. This union is slower but allows it.
        return s.union_all(triangles, grid_size=.01)


def read(name, kinds):
    """Ground polygons of one full-detail tile by kind, in metres from its corner."""
    raw = gzip.decompress(base64.b64decode(re.search(r'"(.+)"', (TILES / f"{name}_1.js").read_text())[1]))
    count, *sizes = np.frombuffer(raw, "<u4", len(kinds) + 1)
    start = 4 * (len(kinds) + 1)
    vertices = np.frombuffer(raw, "<i2", count * 3, start).reshape(-1, 3)[:, :2] / 100
    faces = np.frombuffer(raw, "<u2" if count < 65536 else "<u4", offset=start + count * 6)
    groups = np.split(faces, np.cumsum(sizes)[:-1])
    return {kind: merge_triangles(s.polygons(vertices[group].reshape(-1, 3, 2)))
            for kind, group in zip(kinds, groups) if kind != "kerb" and len(group)}


def problems(tile, kinds):
    """Yield (problem, area, x, y) for one tile."""
    x, y, right, bottom = tile
    layers = read(f"{x}_{y}", kinds)

    def merge(names):
        return s.union_all([layers[k] for k in names if k in layers], grid_size=.01)

    # Shapes at the edge of the tile continue in the next one.
    edge = s.box(0, 0, right - x, bottom - y).buffer(-1)
    paint, bare = merge(PAINT), merge(ROADS)
    road = s.union(paint, bare, grid_size=.01)
    walk = merge(WALKS)
    found = {
        "paint off the road": [p for p in s.get_parts(paint) if not p.intersects(bare)],
        "isolated road": [p for p in s.get_parts(road) if p.area < 5],
        "strip under 0.4 m wide in the road": [
            p for p in s.get_parts(walk) if p.buffer(-.2).is_empty
            and p.boundary.intersection(road.buffer(.02)).length > .8 * p.length],
        "cut lane dash": [p for p in s.get_parts(layers.get("marking", s.Polygon())) if p.area < .08],
    }
    for problem, shapes in found.items():
        for p in shapes:
            if p.area > .01 and p.within(edge):
                yield problem, p.area, x + p.centroid.x, y + p.centroid.y


def check(tile, kinds):
    return list(problems(tile, kinds))


def main():
    head = (TILES / "index.js").read_text()
    decoder = json.JSONDecoder()
    tiles, end = decoder.raw_decode(head, head.index("[["))
    kinds, _ = decoder.raw_decode(head, head.index("[", end))
    left, top = map(float, re.search(r"\[([\d.]+), ([\d.]+)\],\{\"name\"", head[-200:]).groups())
    found = defaultdict(list)
    with ProcessPoolExecutor() as pool:
        for rows in pool.map(check, tiles, [kinds] * len(tiles), chunksize=8):
            for problem, area, x, y in rows:
                found[problem].append((area, left + x, top - y))
    for problem, rows in found.items():
        print(f"{len(rows)} {problem}")
        for area, east, north in sorted(rows, reverse=True)[:5]:
            print(f"  E{east:.0f} N{north:.0f}, {area:.2f} m²")
    print(f"{len(tiles)} tiles checked")
    sys.exit(bool(found))


if __name__ == "__main__":
    main()
