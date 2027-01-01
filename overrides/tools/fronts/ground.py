"""What the finished map has at a house: the height of the ground, where the survey guesses it between buildings, and the ways through it."""

import json
from functools import cache

import numpy as np
import shapely as s
from mapillary import ROOT

from cells import CELL, ORIGIN, TILE, index, listed, load, read_mesh


@cache
def tiles():
    found = index(True)
    return found["kinds"], {(col, row): folder for folder, col, row in listed(found)}


@cache
def surfaces(col, row):
    """The triangles of a tile that one can stand on, in metres from its corner, and a tree of them."""
    kinds, folders = tiles()
    groups, _ = read_mesh(load(ROOT / folders[col, row] / f"{col}_{row}_1.js"), 2 * len(kinds))
    found = np.concatenate([groups[k] for k, kind in enumerate(kinds) if kind not in ("structure", "kerb")]) / 100
    return found, s.STRtree(s.polygons(found[..., :2]))


def height(point, near):
    """The ground at a point in British National Grid, or None. Of several levels, the one next to near."""
    col, row = (int(v) for v in (np.asarray(point) - ORIGIN) * [1, -1] // TILE)
    found, tree = surfaces(col, row)
    spot, heights = (np.asarray(point) - ORIGIN) * [1, -1] - np.multiply((col, row), TILE), []
    for a, b, c in found[tree.query(s.Point(spot), predicate="intersects")]:
        across = np.array([b[:2] - a[:2], c[:2] - a[:2]]).T
        if abs(np.linalg.det(across)) > 1e-9:
            heights.append(float(a[2] + np.linalg.solve(across, spot - a[:2]) @ [b[2] - a[2], c[2] - a[2]]))
    return min(heights, key=lambda high: abs(high - near), default=None)


@cache
def buildings(col, row):
    """The buildings of a cell, as (outline, lower edge, level), and a tree of them."""
    cell = next((cell for cell in index(True)["cells"] if cell[:2] == [col, row]), None)
    if not cell:
        return [], s.STRtree([])
    corner = ORIGIN + np.multiply((col, row), CELL) * [1, -1]
    found = [(s.Polygon(np.reshape(rings[0], (-1, 2)) * [1, -1] + corner).buffer(0), bottom, base)
             for rings, bottom, _, base, *_ in json.loads(load(ROOT / f"out/tiles/{index(True)['pieces'][cell[2]]}/near_{col}_{row}.js"))[1]]
    return found, s.STRtree([shape for shape, *_ in found])


def openings(plan):
    """The ways through a house at ground level, each as its outline and the height of its ceiling above the sea."""
    above, solid = [], []
    for col, row in {tuple(int(v) for v in (np.asarray(point) - ORIGIN) * [1, -1] // CELL) for point in plan.exterior.coords}:
        found, tree = buildings(col, row)
        for shape, bottom, base in (found[i] for i in tree.query(plan, predicate="intersects")):
            if shape.intersection(plan).area > .9 * shape.area:
                (above if bottom > base + 1.5 else solid).append((shape, bottom))
    below = s.union_all([shape for shape, _ in solid]).buffer(.01)
    found = []
    # Several pieces can lie over one way. The lowest is its ceiling.
    for shape, bottom in sorted(above, key=lambda piece: piece[1]) if solid else ():
        for part in s.get_parts(shape.difference(below)):
            if part.area > 2 and not any(part.intersection(other).area > .5 * part.area for other, _ in found):
                found.append((part, bottom))
    return found
