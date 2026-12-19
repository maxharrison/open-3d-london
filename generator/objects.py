"""Compact 3D viewer layers, loaded separately from the ground tiles."""

import json
import sys

import numpy as np
import shapely as s
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

from scenery import features


def number(value):
    value = (value or "").removesuffix("m").strip()
    return float(value) if value.replace(".", "", 1).isdigit() else 0


def write_objects(out, origin, grids, layers):
    def local(xy):
        return (xy - origin) * [1, -1]

    def sample(xy):
        return np.array([map_coordinates(grid, (xy[:, 1] - .5, xy[:, 0] - .5),
                                         order=1, mode="nearest") for grid in grids])

    def save(name, data):
        payload = json.dumps(data, separators=(",", ":"), allow_nan=False)
        (out / f"{name}.js").write_text(f"document.currentScript.loadLayer({payload})\n")
        print(f"{len(data)} {name}", file=sys.stderr)

    buildings = []
    for tags, geom in features("buildings"):
        if tags["building"] in ("no", "roof", "construction") or tags.get("location") == "underground":
            continue
        for part in s.get_parts(geom.buffer(0).simplify(.15)):
            if part.area < 2:
                continue
            floors = number(tags.get("building:levels"))
            height = number(tags.get("height")) or floors * 3.4
            buildings.append((part, tags, floors, height))

    # Median of nearby measured or floor-derived heights avoids copying a
    # single tall tower onto adjacent untagged buildings.
    centres = s.get_coordinates(s.centroid([part for part, *_ in buildings]))
    heights = np.array([h for *_, h in buildings])
    known = heights > 0
    neighbours = cKDTree(centres[known]).query(centres, k=7)[1]
    typical = np.median(heights[known][neighbours], axis=1)
    parks = s.STRtree(layers["garden"])
    blocks = []
    for (part, tags, floors, height), estimate in zip(buildings, typical):
        if not height:
            small = part.area < 40 or (part.area < 200 and parks.query(part.centroid, predicate="within").size)
            height = 3.5 if small else float(estimate)
        rings = [local(np.asarray(r.coords)[:-1]).round(2) for r in s.get_rings(part)]
        ground = sample(rings[0])
        base = float(np.median(ground[1]))
        clearance = number(tags.get("min_height"))
        bottom = base + clearance if clearance else float(ground.min()) - 1
        top = base + height
        if top <= bottom:
            continue
        finish = tags.get("building:material") or tags.get("building:colour")
        blocks.append([[r.ravel().tolist() for r in rings], round(bottom, 2), round(top, 2),
                       round(base, 2), int(floors or max(1, round(height / 3.4))), finish])
    save("buildings", blocks)

    occupied = s.STRtree([p for p, *_ in buildings] + layers["road"] + layers["paved_road"] +
                         layers["sett_road"] + layers["river"] + layers["lake"])
    trees = []
    for tags, point in features("trees"):
        if tags.get("natural") != "tree" or occupied.query(point, predicate="within").size:
            continue
        xy = local(s.get_coordinates(point))
        trees.append([*xy[0].round(2).tolist(), int(tags["osm_id"]), *sample(xy)[:, 0].astype(float).round(2).tolist()])
    save("trees", trees)
