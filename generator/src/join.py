"""The last step of a build: join the pieces of the map, and list what they hold in index.js and models.js.

Two pieces work out the street on the line between them on their own, so a point there can differ by some centimetres.
The piece to the east or to the south takes over the points of the other one."""

import json
import sys

import numpy as np

from cells import ORIGIN, OUT, TILE, load, pack_mesh, save, unpack

# The most that a point can move, in centimetres. Kerbs are searched in steps of 25 cm and then smoothed, so a close
# choice between two steps can move an edge by a little more than 10 cm.
REACH = 15


class Mesh:
    """One file of a tile. Its line is the edge that it shares with a tile of another piece."""

    def __init__(self, path, kinds, axis, end):
        self.path, self.axis, self.level = path, axis, end * TILE * 100
        self.sizes, self.vertices, self.index, self.rest = unpack(load(path), 2 * len(kinds))
        # Kerbs and walls hang on the surfaces, and one can run down into the ground where the other tile has none.
        self.solid = [kinds.index(kind) + half for kind in ("structure", "kerb") for half in (0, len(kinds))]

    def triangles(self):
        """The triangles of the surfaces with two corners or more on the line."""
        groups = np.repeat(np.arange(len(self.sizes)), np.array(self.sizes) // 3)
        on = self.vertices[self.index.reshape(-1, 3), self.axis] == self.level
        return np.flatnonzero((on.sum(axis=1) > 1) & ~np.isin(groups, self.solid))

    def points(self):
        """The points of the surfaces on the line, as their place along it and their height."""
        surface = ~np.isin(np.repeat(np.arange(len(self.sizes)), self.sizes), self.solid)
        used = self.vertices[np.unique(self.index[surface])]
        return {tuple(point) for point in used[used[:, self.axis] == self.level][:, [1 - self.axis, 2]].tolist()}

    def move(self, point, other):
        at = (self.vertices[:, [self.axis, 1 - self.axis, 2]] == (self.level, *point)).all(axis=1)
        self.vertices[np.ix_(at, [1 - self.axis, 2])] = other

    def nearest(self, point):
        """The triangle and corner where the side nearest to a point starts, and the height of that side there."""
        found = []
        for k in self.triangles().tolist():
            corners = self.vertices[self.index[3 * k:3 * k + 3]]
            for i in range(3):
                a, b = corners[i], corners[(i + 1) % 3]
                if a[self.axis] == b[self.axis] == self.level:
                    (u, low), (v, high) = a[[1 - self.axis, 2]].tolist(), b[[1 - self.axis, 2]].tolist()
                    if min(u, v) < point[0] < max(u, v):
                        height = low + (high - low) * (point[0] - u) / (v - u)
                        found.append((abs(height - point[1]), k, i, round(height)))
        return min(found, default=(np.inf, None, None, None))

    def insert(self, point, k, i):
        """Split a triangle at a point on the side that starts at its corner i."""
        a, b, c = np.roll(self.index[3 * k:3 * k + 3], -i)
        new = len(self.vertices)
        vertex = [0, 0, point[1]]
        vertex[self.axis], vertex[1 - self.axis] = self.level, point[0]
        self.vertices = np.vstack([self.vertices, vertex])
        self.index[3 * k:3 * k + 3] = a, new, c
        self.index = np.insert(self.index, 3 * k + 3, [new, b, c])
        self.sizes[np.searchsorted(np.cumsum(self.sizes), 3 * k, side="right")] += 3

    def save(self):
        # Two corners of a triangle can have moved to one point.
        corners = self.vertices[self.index].reshape(-1, 3, 3)
        flat = (corners == np.roll(corners, 1, axis=1)).all(axis=2).any(axis=1)
        groups = np.repeat(np.arange(len(self.sizes)), np.array(self.sizes) // 3)
        sizes = 3 * np.bincount(groups[~flat], minlength=len(self.sizes))
        index = self.index.reshape(-1, 3)[~flat].ravel()
        save(self.path, "tile", pack_mesh(sizes.tolist(), self.vertices, index) + self.rest)


def stitch(first, second):
    """Give both tiles the same points on the line between them. Return the most that a point moved."""
    ours, theirs = first.points(), second.points()
    if ours == theirs:
        return 0
    most = 0

    def near(point, points):
        """The nearest of some points. A corner of the tile stays a corner."""
        points = [other for other in points if point[0] not in (0, TILE * 100) or other[0] == point[0]]
        return min(((np.hypot(p - point[0], q - point[1]), (p, q)) for p, q in points), default=(np.inf, None))

    for point in sorted(theirs - ours):
        far, other = near(point, ours - theirs)
        if far > REACH:
            far, other = near(point, ours)
        if far > REACH:
            # Only the second tile has this point, so the first one gets it too, on its own line.
            far, k, i, height = first.nearest(point)
            if far > REACH:
                raise ValueError(f"{first.path} has nothing near {point}, a point of {second.path}")
            other = point[0], height
            first.insert(other, k, i)
        second.move(point, other)
        most = max(most, far)
    for point in sorted(first.points() - second.points()):
        far, k, i, _ = second.nearest(point)
        if far <= REACH:
            second.insert(point, k, i)
        else:
            # The surface ends just before this point in the second tile.
            far, other = near(point, second.points())
            if far > REACH or point[0] in (0, TILE * 100):
                raise ValueError(f"{second.path} has nothing near {point}, a point of {first.path}")
            first.move(point, other)
        most = max(most, far)
    if first.points() != second.points():
        raise ValueError(f"{first.path} and {second.path} still differ")
    first.save()
    second.save()
    return most


def join(folders, pieces):
    """Stitch the tiles on the lines between pieces."""
    homes = {(4 * col + bit % 4, 4 * row + bit // 4): i for i, piece in enumerate(pieces)
             for col, row, tiles, *_ in piece["cells"] for bit in range(16) if tiles >> bit & 1}
    moved, failed = [], []
    # From the north-west, so that the two tiles before a corner already agree.
    for col, row in sorted(homes, key=lambda tile: (tile[1], tile[0])):
        piece = homes[col, row]
        for axis, other in enumerate(((col - 1, row), (col, row - 1))):
            if homes.get(other, piece) == piece:
                continue
            for step in (1, 8):
                pair = [Mesh(folders[homes[tile]] / f"{tile[0]}_{tile[1]}_{step}.js", pieces[0]["kinds"], axis, end)
                        for tile, end in ((other, 1), ((col, row), 0))]
                try:
                    moved.append(stitch(*pair))
                except ValueError as error:
                    failed.append(str(error))
    if moved:
        print(f"{len(moved)} tile edges compared between pieces, {np.count_nonzero(moved)} changed by up to "
              f"{max(moved):.0f} cm")
    return failed


def disputed(folders, pieces):
    """Buildings that cross a line between two pieces and are not in exactly one of them."""
    built = {(cell[0], cell[1]): i for i, piece in enumerate(pieces) for cell in piece["cells"]}
    said = {}
    for i, piece in enumerate(pieces):
        for key, homes in piece["shared"].items():
            said.setdefault(key, {})[i] = sorted(map(tuple, homes))
    for key, homes in said.items():
        # The piece that holds the building has to know it too.
        owners = {built[home] for places in homes.values() for home in places if home in built}
        if len(set(map(tuple, homes.values()))) > 1 or not owners <= set(homes):
            yield f"{key}: " + ", ".join(f"{folders[i].name} puts it in {places}" for i, places in homes.items())


def main():
    folders = sorted(path.parent for path in OUT.glob("*/piece.json"))
    pieces = [json.loads((folder / "piece.json").read_text()) for folder in folders]
    if problems := [*join(folders, pieces), *disputed(folders, pieces)]:
        sys.exit(f"The pieces do not fit in {len(problems)} places\n" + "\n".join(problems))
    cells = sorted([col, row, i, *rest] for i, piece in enumerate(pieces) for col, row, *rest in piece["cells"])
    size = [max(cell[axis] for cell in cells) + 1 for axis in (0, 1)]
    index = {"format": 2, "name": pieces[0]["name"], "origin": ORIGIN.tolist(), "size": size,
             "kinds": pieces[0]["kinds"], "pieces": [folder.name for folder in folders], "cells": cells}
    models = [model for piece in pieces for model in piece["models"]]
    for model in models:
        model[9] = {cell: rows for piece in pieces for cell, rows in piece["gone"].get(model[0], {}).items()}
    cranes = [crane for piece in pieces for crane in piece["cranes"]]
    for name, call, value in (("index", "showMap", index), ("models", "document.currentScript.loadLayer", models),
                              ("cranes", "document.currentScript.cranes", cranes)):
        text = json.dumps(value, separators=(",", ":"), allow_nan=False)
        (OUT / f"{name}.js").write_text(f"{call}({text})\n")


if __name__ == "__main__":
    main()
