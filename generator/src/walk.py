"""Check whether people can walk from the street down into a model, such as a station, in a finished map.

For each outline in `opens` of a place, it walks from the street round it over a grid, with the steps and the headroom
of a person, and says how far down somebody comes and how much floor there is. It also looks for holes: points in and
round an opening with no ground, no model and no building. Run it in the folder that holds out/tiles and overrides:

uv run --locked generator/src/walk.py goodge-street-tube warren-street-tube"""

import argparse
import json
from collections import defaultdict, deque
from pathlib import Path

import numpy as np
import shapely as s

from cells import CELL, ORIGIN, OUT, TILE, index, load, read_mesh
from models import triangles

# The grid, the highest step, the headroom, and how far above the feet a wall begins to stop somebody, in metres.
GRID, STEP, HEAD, KNEE = .2, .35, 1.8, .6
# The walk starts between NEAR and FAR from the opening, and goes no further than ROUND on the street.
NEAR, FAR, ROUND = 18, 21, 25
# What stands this far from an opening can matter, and a floor counts from this size.
AROUND, FLOOR = 900, 300


def places_of(names):
    """The source file of every model in overrides/, and the openings of the places to check."""
    files, openings = {}, defaultdict(list)
    for path in sorted(Path("overrides/places").glob("*/models.geojson")):
        for entry in json.loads(path.read_text())["features"]:
            props, name = entry["properties"], entry["id"].removeprefix("local:model-")
            if props.get("file"):
                files[name] = path.parent / props["file"]
            if path.parent.name in names:
                openings[path.parent.name] += [(s.Polygon([corner[:2] for corner in ring]), props["level"], name)
                                               for ring in props.get("opens", ())]
    return files, openings


class Box:
    """Every floor and every wall in a block of the map, on a grid."""
    def __init__(self, west, south, east, north, low, high):
        self.corner, self.low = np.array([west, south]), low
        self.bounds = np.array([[west, south, low], [east, north, high]])
        self.size = tuple((np.ceil((self.bounds[1, :2] - self.corner) / GRID)).astype(int) + 1)
        self.walls = np.zeros((*self.size, int((high - low) / GRID) + 1), dtype=bool)
        self.parts = []
        x, y = np.meshgrid(*(np.arange(n) * GRID for n in self.size), indexing="ij")
        self.x, self.y = x + west, y + south

    def add(self, shapes, street):
        """Put triangles in, as rows of three corners. street says whether they are the ground of the map."""
        low, high = shapes.min(axis=1), shapes.max(axis=1)
        shapes = shapes[((high > self.bounds[0]) & (low < self.bounds[1])).all(axis=1)]
        normals = np.cross(shapes[:, 1] - shapes[:, 0], shapes[:, 2] - shapes[:, 0])
        size = np.linalg.norm(normals, axis=1)
        shapes, normals, size = (values[size > 1e-9] for values in (shapes, normals, size))
        flat = abs(normals[:, 2]) > .5 * size
        for shape, normal in zip(shapes[flat], normals[flat]):
            first = np.maximum(np.ceil((shape[:, :2].min(axis=0) - self.corner) / GRID).astype(int), 0)
            last = np.floor((shape[:, :2].max(axis=0) - self.corner) / GRID).astype(int)
            last = np.minimum(last, np.array(self.size) - 1)
            if (last < first).any():
                continue
            i, j = np.meshgrid(*(np.arange(a, b + 1) for a, b in zip(first, last)), indexing="ij")
            at = np.stack([i, j], axis=-1) * GRID + self.corner
            inside = np.ones(i.shape, dtype=bool)
            for a, b in zip(shape[:, :2], np.roll(shape[:, :2], -1, axis=0)):
                inside &= np.sign(normal[2]) * ((b - a)[0] * (at - a)[..., 1] - (b - a)[1] * (at - a)[..., 0]) >= -1e-6
            height = shape[0, 2] - (at - shape[0, :2]) @ normal[:2] / normal[2]
            self.parts.append(np.stack([i[inside], j[inside], height[inside], np.full(inside.sum(), street)], axis=-1))
        for a, b, c in shapes[~flat]:
            longest = max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b))
            u, v = np.meshgrid(*[np.linspace(0, 1, min(int(longest / .12) + 2, 1500))] * 2)
            points = a + u[u + v <= 1.0001][:, None] * (b - a) + v[u + v <= 1.0001][:, None] * (c - a)
            spots = np.c_[np.round((points[:, :2] - self.corner) / GRID), (points[:, 2] - self.low) // GRID].astype(int)
            self.walls[tuple(spots[((spots >= 0) & (spots < self.walls.shape)).all(axis=1)].T)] = True

    def close(self):
        floors = np.concatenate(self.parts)
        spot = (floors[:, 0] * self.size[1] + floors[:, 1]).astype(int)
        order = np.lexsort((floors[:, 2], spot))
        self.floors = floors[order]
        self.start = np.searchsorted(spot[order], np.arange(self.size[0] * self.size[1] + 1))

    def at(self, i, j):
        spot = i * self.size[1] + j
        return self.floors[self.start[spot]:self.start[spot + 1]]

    def free(self, i, j, height):
        """Whether somebody can stand there."""
        above = self.at(i, j)[:, 2]
        low, high = int(np.ceil((height + KNEE - self.low) / GRID)), int((height + HEAD - GRID - self.low) / GRID)
        return not ((above > height + .4) & (above < height + HEAD)).any() and not self.walls[i, j, low:high].any()


def fill(box, files, openings, found, rows):
    """Put the models, the ground and the buildings of the map into a box. Return the outlines of the buildings."""
    here, hidden = np.array(openings[0][0].centroid.coords[0]), defaultdict(set)
    for name, _, x, y, z, turn, *_, gone, _ in (row[:11] for row in rows):
        for cell, numbers in gone.items():
            hidden[cell] |= set(numbers)
        place = ORIGIN + np.array([x, -z])
        if name in files and not turn and np.linalg.norm(place - here) < AROUND:
            shape = triangles(files[name]).astype(float)
            box.add(np.stack([shape[..., 0] + place[0], place[1] - shape[..., 2], shape[..., 1] + y], axis=-1), False)
    pieces = {(col, row): OUT / found["pieces"][piece] for col, row, piece, *_ in found["cells"]}
    (west, south, _), (east, north, high) = box.bounds
    first, last = (((np.array(corner) - ORIGIN) * [1, -1] // TILE).astype(int)
                   for corner in ((west, north), (east, south)))
    buildings, per, near = [], CELL // TILE, set()
    for col in range(first[0], last[0] + 1):
        for row in range(first[1], last[1] + 1):
            cell = col // per, row // per
            if cell in pieces:
                near.add(cell)
                groups, _ = read_mesh(load(pieces[cell] / f"{col}_{row}_1.js"), 2 * len(found["kinds"]))
                for group in filter(len, groups):
                    flat = (group[..., :2] / 100 + np.multiply((col, row), TILE)) * [1, -1] + ORIGIN
                    box.add(np.concatenate([flat, group[..., 2:] / 100], axis=-1), True)
    for cell in sorted(near):
        name = f"{cell[0]}_{cell[1]}"
        for number, row in enumerate(json.loads(load(pieces[cell] / f"near_{name}.js"))[1]):
            rings = [(np.reshape(ring, (-1, 2)) + np.multiply(cell, CELL)) * [1, -1] + ORIGIN for ring in row[0]]
            shape = s.Polygon(rings[0], rings[1:]).buffer(0)
            if number in hidden[name] or row[1] > high or not shape.intersects(s.box(west, south, east, north)):
                continue
            buildings.append(shape)
            foot, top = (int(max(height - box.low, 0) / GRID) for height in row[1:3])
            box.walls[..., foot:top][s.contains_xy(shape, box.x, box.y)] = True
    return buildings


def walk(box, away, level):
    """Where somebody gets to from the street, as the heights of the spots that they reach."""
    starts = [(i, j, row[2]) for i, j in zip(*np.nonzero((away > NEAR) & (away < FAR)))
              for row in box.at(i, j) if row[3] and abs(row[2] - level) < 2 and box.free(i, j, row[2])]
    seen, todo = {(i, j, round(height, 2)) for i, j, height in starts}, deque(starts)
    while todo:
        i, j, height = todo.popleft()
        for k, l in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if not (0 <= k < box.size[0] and 0 <= l < box.size[1]) or away[k, l] > ROUND and height > level - 2.5:
                continue
            for row in box.at(k, l):
                spot = k, l, round(row[2], 2)
                if abs(row[2] - height) <= STEP and spot not in seen and box.free(k, l, row[2]):
                    seen.add(spot)
                    todo.append((k, l, row[2]))
    return np.array([height for *_, height in seen])


def main(names):
    files, every = places_of(names)
    found = index(True)
    text = (OUT / "models.js").read_text()
    rows = json.loads(text[text.index("(") + 1:text.rindex(")")])
    for name in names:
        openings = every[name]
        if not openings:
            print(f"{name}: no openings")
            continue
        folder = next(path.parent for key, path in files.items() if key == openings[0][2])
        corners = np.concatenate([triangles(path).reshape(-1, 3) for path in files.values() if path.parent == folder])
        entry = {entry["id"].removeprefix("local:model-"): entry for entry in json.loads(
            (folder.parent / "models.geojson").read_text())["features"]}[openings[0][2]]
        east, north = entry["geometry"]["coordinates"][:2]
        level = max(level for _, level, _ in openings)
        area = s.union_all([shape for shape, *_ in openings]).buffer(28).bounds
        box = Box(min(area[0], east + corners[:, 0].min()), min(area[1], north - corners[:, 2].max()),
                  max(area[2], east + corners[:, 0].max()), max(area[3], north - corners[:, 2].min()),
                  openings[0][1] + corners[:, 1].min() - 1, level + 6)
        buildings = fill(box, files, openings, found, rows)
        box.close()
        for shape, height, model in openings:
            away = s.distance(s.points(box.x, box.y), shape)
            reached = walk(box, away, height)
            deep = np.unique((reached[reached < height - 2.5] * 2).round() / 2, return_counts=True)
            floors = [f"{at:.1f}" for at, count in zip(*deep) if count * GRID ** 2 > FLOOR]
            middle = shape.centroid
            print(f"{model} at E{middle.x:.0f} N{middle.y:.0f}: the street is at {height} m, somebody gets down to "
                  f"{reached.min(initial=height):.1f} m, with large floors at {', '.join(floors) or 'no height'}")
        ring = s.union_all([shape for shape, *_ in openings]).buffer(4)
        solid = s.union_all(buildings).buffer(.02) if buildings else s.Polygon()
        open_spots = [(box.x[i, j], box.y[i, j]) for i, j in zip(*np.nonzero(s.contains_xy(ring, box.x, box.y)))
                      if not len(box.at(i, j)) and not solid.contains(s.Point(box.x[i, j], box.y[i, j]))]
        holes = s.union_all([s.Point(spot).buffer(GRID * .6, cap_style="square") for spot in open_spots])
        for hole in s.get_parts(holes):
            if hole.area > .3:
                print(f"{name}: a hole of {hole.area:.1f} m² at E{hole.centroid.x:.1f} N{hole.centroid.y:.1f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("places", nargs="+", help="folders in overrides/places")
    main(parser.parse_args().places)
