"""Compact 3D viewer layers, loaded separately from the ground tiles."""

import json
import sys
import zlib

import numpy as np
import shapely as s
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

from scenery import features


def number(value):
    value = (value or "").removesuffix("m").strip()
    return float(value) if value.replace(".", "", 1).isdigit() else 0


def write_objects(out, origin, terrain, layers):
    def local(xy):
        return (xy - origin) * [1, -1]

    def sample(xy):
        return map_coordinates(terrain, (xy[:, 1] - .5, xy[:, 0] - .5), order=1, mode="nearest")

    def save(name, data):
        payload = json.dumps(data, separators=(",", ":"), allow_nan=False)
        (out / f"{name}.js").write_text(f"document.currentScript.loadLayer({payload})\n")
        print(f"{len(data)} {name}", file=sys.stderr)

    outlines, parts = [], []
    for tags, geom in features("buildings"):
        is_part = tags.get("building:part") not in (None, "no")
        kind = tags.get("building:part") if is_part else tags.get("building")
        if kind in (None, "no", "construction") or tags.get("location") == "underground":
            continue
        if kind == "roof" and not is_part:
            continue
        floors = number(tags.get("building:levels"))
        height = number(tags.get("height")) or floors * 3.4
        clearance = number(tags.get("min_height")) or number(tags.get("building:min_level")) * 3.4
        if height <= clearance:
            is_part = False
        if not is_part and not tags.get("building"):
            continue
        target = parts if is_part else outlines
        for polygon in s.get_parts(geom.buffer(0)):
            # Spires and columns can be much smaller than a standalone building.
            if is_part or polygon.area >= 2:
                target.append((polygon, tags, floors, height, clearance))

    # Match before simplifying so shared OSM edges coincide. Stacked parts
    # share the outline's ground datum, even on sloping streets.
    index = s.STRtree([row[0] for row in outlines])
    children = [[] for _ in outlines]
    detached = []
    for row in parts:
        polygon = row[0]
        overlap = [(polygon.intersection(index.geometries[i]).area, i) for i in index.query(polygon)]
        area, parent = max(overlap, default=(0, None))
        if area >= .9 * polygon.area:
            children[parent].append(row)
        else:
            detached.append(row)

    # Estimate missing outline heights from nearby buildings, counting each
    # tower once regardless of how many parts it has.
    centres = s.get_coordinates(s.centroid(index.geometries))
    heights = np.array([row[3] for row in outlines])
    known = heights > 0
    neighbours = cKDTree(centres[known]).query(centres, k=7)[1]
    typical = np.median(heights[known][neighbours], axis=1)
    parks = s.STRtree(layers["garden"])
    blocks = []

    def ground_at(polygon):
        return sample(local(np.asarray(polygon.exterior.coords)[:-1]))

    def block(row, base, inherited=None):
        polygon, tags, floors, height, clearance = row
        rings = [local(np.asarray(r.coords)[:-1]).round(2) for r in s.get_rings(polygon)]
        bottom = base + clearance if clearance else float(ground_at(polygon).min()) - 1
        top = base + height
        if top <= bottom:
            return
        finish = tags.get("building:material") or tags.get("building:colour") or inherited
        blocks.append([[r.ravel().tolist() for r in rings], round(bottom, 2), round(top, 2),
                       round(base, 2), int(floors or max(1, round(height / 3.4))), finish])

    for (polygon, tags, floors, height, clearance), rows, estimate in zip(outlines, children, typical):
        base = float(np.median(ground_at(polygon)))
        if not height:
            small = polygon.area < 40 or (polygon.area < 200 and parks.query(polygon.centroid, predicate="within").size)
            height = 3.5 if small else float(estimate)
        for row in rows:
            block(row, base, tags.get("building:material") or tags.get("building:colour"))
        if rows:
            polygon = polygon.difference(s.union_all([row[0] for row in rows]))
        else:
            polygon = polygon.simplify(.15)
        for remainder in s.get_parts(polygon):
            if remainder.area >= 2:
                block((remainder, tags, floors, height, clearance), base)
    for row in detached:
        block(row, float(np.median(ground_at(row[0]))))
    save("buildings", blocks)

    occupied = s.STRtree([p for p, *_ in outlines + detached] + layers["road"] + layers["paved_road"] +
                         layers["sett_road"] + layers["river"] + layers["lake"])
    trees = []
    for tags, point in features("trees"):
        if tags.get("natural") != "tree" or occupied.query(point, predicate="within").size:
            continue
        xy = local(s.get_coordinates(point))
        key = tags["osm_id"]
        seed = zlib.crc32(key.encode()) if key.startswith("local:") else int(key)
        trees.append([*xy[0].round(2).tolist(), seed, round(float(sample(xy)[0]), 2)])
    save("trees", trees)
