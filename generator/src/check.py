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

from decks import DEPTH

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
    """Triangles of one full-detail tile by kind, in metres from its corner, for the ground and for the decks."""
    raw = gzip.decompress(base64.b64decode(re.search(r'"(.+)"', (TILES / f"{name}_1.js").read_text())[1]))
    count, *sizes = np.frombuffer(raw, "<u4", 2 * len(kinds) + 1)
    start = 4 * (2 * len(kinds) + 1)
    vertices = np.frombuffer(raw, "<i2", count * 3, start).reshape(-1, 3) / 100
    faces = np.frombuffer(raw, "<u2" if count < 65536 else "<u4", offset=start + count * 6)
    groups = [vertices[group].reshape(-1, 3, 3) for group in np.split(faces, np.cumsum(sizes)[:-1])]
    return [{kind: group for kind, group in zip(kinds, half) if len(group)}
            for half in (groups[:len(kinds)], groups[len(kinds):])]


def problems(tile, kinds):
    """Yield (problem, area, x, y) for one tile."""
    x, y, right, bottom = tile
    ground, decks = read(f"{x}_{y}", kinds)
    layers = {kind: merge_triangles(s.polygons(group[..., :2])) for kind, group in ground.items() if kind != "kerb"}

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
    if "river" in ground:
        found["river bank with no wall"] = open_banks(ground, decks.get("structure", np.empty((0, 6, 3))))
    if decks:
        found |= deck_problems(ground, decks)
    for problem, shapes in found.items():
        for p in shapes:
            if p.area > .01 and p.within(edge):
                yield problem, p.area, x + p.centroid.x, y + p.centroid.y


def heights(triangles, points):
    """Greatest height of the triangles at each point, or NaN outside them. The river runs on under its banks."""
    a, b, c = triangles[:, 0], triangles[:, 1], triangles[:, 2]
    found = np.full(len(points), np.nan)
    i, k = s.STRtree(s.polygons(triangles[..., :2])).query(s.points(points), predicate="dwithin", distance=.005)
    u, v, d = b[k] - a[k], c[k] - a[k], points[i] - a[k, :2]
    area = u[:, 0] * v[:, 1] - v[:, 0] * u[:, 1]
    p, q = (d[:, 0] * v[:, 1] - v[:, 0] * d[:, 1]) / area, (u[:, 0] * d[:, 1] - d[:, 0] * u[:, 1]) / area
    np.fmax.at(found, i, a[k, 2] + p * u[:, 2] + q * v[:, 2])
    return found


def sides(shape):
    """Points every 25 cm along the edges of a shape, with half a metre out from it, one line at a time."""
    for line in s.get_parts(shape.boundary):
        at = np.arange(.125, line.length, .25)
        if len(at):
            p, q = (s.get_coordinates(line.interpolate(at + d)) for d in (-.05, .05))
            middle, out = (p + q) / 2, (q - p)[:, ::-1] * [-1, 1]
            out *= .5 / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)
            out[s.contains_xy(shape, *(middle + out).T)] *= -1
            yield middle, out


def standing(built):
    """The upright faces among the walls, as lines."""
    level = abs(built[:, 1, :2] - built[:, 2, :2]).max(axis=1) < .005
    upright = built[level & (abs(built[:, 0] - built[:, 1]).max(axis=1) > .01)]
    return upright, s.STRtree(s.linestrings(upright[:, :2, :2]))


def runs(mask):
    """The first and last place of each run of at least three in a mask."""
    ends = np.flatnonzero(np.diff(np.r_[False, mask, False])).reshape(-1, 2)
    return ends[ends[:, 1] - ends[:, 0] >= 3]


def open_banks(ground, built):
    """Where the land ends above the river or a beach, and no wall stands there. The river runs on below its banks.
    River stairs are open at the sides."""
    wet = np.concatenate([ground[kind] for kind in ("river", "gravel") if kind in ground])
    dry = [group for kind, group in ground.items() if kind not in ("river", "gravel", "lake", "steps", "kerb")]
    if not dry:
        return []
    dry = np.concatenate(dry)
    river = s.union_all(s.polygons(ground["river"][..., :2]), grid_size=.01).buffer(-.2)
    upright, rails = standing(built)
    found = []
    for middle, out in sides(s.union_all(s.polygons(dry[..., :2]), grid_size=.01).buffer(.02).buffer(-.02)):
        over = s.contains_xy(river, *middle.T)
        if not over.any():
            continue
        level, below = heights(dry, middle - .1 * out), heights(wet, middle + out)
        i, k = rails.query(s.points(middle), predicate="dwithin", distance=.6)
        walled = np.zeros(len(middle), dtype=bool)
        walled[i[upright[k, 2, 2] > level[i] - .3]] = True
        for a, b in runs(over & ~walled & (level - below > .7)):
            found.append(s.linestrings(middle[a:b]).buffer(.2))
    return found


def deck_problems(ground, decks):
    def triangles(level, kinds=None):
        chosen = [group for kind, group in level.items()
                  if (kind in kinds if kinds else kind not in ("structure", "kerb"))]
        return np.concatenate(chosen or [np.empty((0, 3, 3))])

    road, deck, soil = triangles(decks, ROADS + PAINT), triangles(decks), triangles(ground)
    flat, middle = s.polygons(road[..., :2]), road.mean(axis=1)
    normal = np.cross(road[:, 1] - road[:, 0], road[:, 2] - road[:, 0])
    slope = np.linalg.norm(normal[:, :2], axis=1) / np.maximum(abs(normal[:, 2]), 1e-9)
    above = middle[:, 2] - heights(soil, middle[:, :2])
    room = middle[:, 2] - DEPTH - heights(triangles(ground, ROADS + PAINT), middle[:, :2])

    def where(mask):
        return [p for p in s.get_parts(s.union_all(flat[mask], grid_size=.01)) if p.area > 1]

    # Every edge with a drop needs a wall that stands above the road.
    outline = s.union_all(s.polygons(deck[..., :2]), grid_size=.01).buffer(.02).buffer(-.02)
    built = decks.get("structure", np.empty((0, 6, 3)))
    upright, rails = standing(built)
    open_edges = []
    for middle, out in sides(outline):
        level = heights(deck, middle - .1 * out)
        beside = np.fmax(*(heights(group, middle + out) for group in (deck, soil)))
        i, k = rails.query(s.points(middle), predicate="dwithin", distance=.45)
        guarded = np.zeros(len(middle), dtype=bool)
        guarded[i[upright[k, 2, 2] > level[i] + .5]] = True
        for a, b in runs(~guarded & (level - beside > 1)):
            open_edges.append(s.linestrings(middle[a:b]).buffer(.2))

    # Where no wall stands along its edge, a deck has to meet another surface at the same height.
    walls = s.union_all(s.linestrings(built[:, :2, :2])).buffer(.5)
    steps = []
    for line in s.get_parts(outline.boundary.difference(walls)):
        if line.length < 1:
            continue
        at = np.arange(.5, line.length, 1)
        p, q = (s.get_coordinates(line.interpolate(at + d)) for d in (-.1, .1))
        out = (q - p)[:, ::-1] * [-1, 1] / 2
        inside, others = (np.stack([heights(level, (p + q) / 2 + side * out) for side in (1, -1)])
                          for level in (deck, soil))
        gap = np.fmin(np.nanmax(inside, axis=0) - np.nanmin(inside, axis=0),
                      np.nanmin(abs(np.nanmax(inside, axis=0) - others), axis=0))
        meets = np.isfinite(inside).all(axis=0) | np.isfinite(gap)
        steps.extend(s.buffer(s.points((p + q)[(gap > .05) | ~meets] / 2), .5))
    return {"deck road steeper than 12%": where(slope > .12),
            "ground showing through a deck": where((above < .3) & (above > -3)),
            "deck less than 4 m above a road": where((room < 4) & (room > -.5)),
            "step at the end of a deck": steps,
            "deck edge with a drop and no wall": open_edges}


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
