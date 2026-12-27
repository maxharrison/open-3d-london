"""The grid of the map, and how its files are packed. PIECES.md describes the format."""

import base64
import gzip
import json
import re
import struct
from collections import defaultdict
from pathlib import Path

import numpy as np

OUT = Path("out/tiles")
AREA = Path("data/build/area.json")

# The north-west corner of the map in British National Grid. A cell has 4 by 4 tiles.
ORIGIN = np.array([517490, 188501])
TILE = 192
CELL = 4 * TILE
# Points in the far file of a cell count from its centre, in steps of 2 cm.
STEP = 50


def cell_of(xy):
    """The column and row of the cell that holds a point in British National Grid."""
    col, row = np.floor((np.asarray(xy) - ORIGIN) * [1, -1] / CELL).astype(int)
    return int(col), int(row)


def read_area():
    """What boundary.py says about the area of this build."""
    return json.loads(AREA.read_text())


def edges(first, last):
    """The west, south, east and north edge of a block of cells in British National Grid."""
    west, north = ORIGIN + np.multiply(first, CELL) * [1, -1]
    east, south = ORIGIN + np.add(last, 1) * CELL * [1, -1]
    return [int(edge) for edge in (west, south, east, north)]


def inside(xy, about):
    """Whether this build writes what stands at a point in British National Grid. A piece of the big map leaves out
    its margin."""
    west, south, east, north = about["core"]
    return west <= xy[0] < east and south < xy[1] <= north


def planes(values, width):
    """Whole numbers as bytes, with all the lowest bytes first."""
    values = np.asarray(values).astype("<i8").view("u1").reshape(-1, 8)
    return values[:, :width].T.tobytes()


def differences(values, width):
    """The steps from each number to the next, zigzagged. Numbers of two bytes wrap."""
    steps = np.diff(np.asarray(values, dtype=np.int64), prepend=0)
    if width == 2:
        steps = (steps + 2**15) % 2**16 - 2**15
    return planes(steps << 1 ^ steps >> 63, width)


def pack_mesh(sizes, vertices, index):
    """Triangles in groups of the given sizes."""
    head = struct.pack(f"<{len(sizes) + 1}I", len(vertices), *sizes)
    return head + b"".join(differences(axis, 2) for axis in vertices.T) + pack_index(index, len(vertices))


def pack_index(index, count):
    return differences(index, 3 if count < 2**16 else 4)


def undo(raw, count, width):
    """The numbers that differences packed."""
    raw = np.frombuffer(raw, "u1", count * width).reshape(width, count).astype(np.int64)
    zigzag = (raw << 8 * np.arange(width)[:, None]).sum(axis=0)
    return np.cumsum(zigzag >> 1 ^ -(zigzag & 1))


def unpack(raw, groups):
    """What pack_mesh packed, and the bytes after it."""
    count, *sizes = np.frombuffer(raw, "<u4", groups + 1).tolist()
    at = 4 * (groups + 1)
    vertices = np.stack([undo(raw[at + 2 * count * axis:], count, 2) for axis in range(3)], axis=1)
    vertices = (vertices + 2**15) % 2**16 - 2**15
    at += 6 * count
    total, width = sum(sizes), 3 if count < 2**16 else 4
    return sizes, vertices, undo(raw[at:], total, width), raw[at + total * width:]


def read_mesh(raw, groups):
    """The corners of the triangles in each group, as whole numbers, and the bytes after them."""
    sizes, vertices, index, rest = unpack(raw, groups)
    return np.split(vertices[index].reshape(-1, 3, 3), np.cumsum(sizes)[:-1] // 3), rest


def split(objects, homes, trees, corner, about):
    """Share out the buildings and trees between the cells. objects holds the styles, rows, roof plant, facades, doors
    and stacks, as in FACADES.md, and homes has the cell of each row. Their points count from corner, which itself
    counts from the origin of the map. Return the near file of each cell as a list, and the cell and row number of
    each row. Buildings without a cell and trees outside the core are left out."""
    styles, rows, *kept = objects
    plant, facades, doors, stacks = kept
    cells = defaultdict(lambda: [{}, [], {}, {}, {}, {}, []])
    places = []
    for number, (row, home) in enumerate(zip(rows, homes)):
        if home is None:
            places.append(None)
            continue
        used, own, *_, planted = cells[home]
        shift = corner - np.multiply(home, CELL)

        def moved(points, step=2):
            """Points with the first two of every few numbers moved to the corner of the cell."""
            points = np.reshape(points, (-1, step)).astype(float)
            points[:, :2] += shift
            return points.round(2).ravel().tolist()

        def pooled(value, pool):
            return pool.setdefault(json.dumps(value), len(pool))
        row = [[moved(ring) for ring in row[0]], *row[1:]]
        row[5] = pooled(styles[row[5]], used)
        if row[7] >= 0:
            back, *facade = facades[row[7]]
            row[7] = pooled([pooled(styles[back], used), *facade], cells[home][3])
        if len(row) > 15:
            row[15] = [moved(ring) for ring in row[15]]
        for i, (source, step) in enumerate(((plant, 2), (doors, 0), (stacks, 4))):
            if values := source.get(number, source.get(str(number))):
                cells[home][(2, 4, 5)[i]][len(own)] = moved(values, step) if step else values
        places.append((home, len(own)))
        own.append(row)
    for tree in trees:
        xy = corner + tree[:2]
        if not inside(ORIGIN + xy * [1, -1], about):
            continue
        home = tuple(int(n) for n in xy // CELL)
        cells[home][6].append([*(xy - np.multiply(home, CELL)).round(2).tolist(), *tree[2:]])
    for cell in cells.values():
        for pool in (0, 3):
            cell[pool] = [json.loads(value) for value in cell[pool]]
    return cells, places


def index(every=False):
    """The value that index.js gives the page, with only the cells of the last build, or with every cell."""
    text = (OUT / "index.js").read_text()
    value = json.loads(text[text.index("(") + 1:text.rindex(")")])
    if every:
        return value
    piece = value["pieces"].index(read_area()["piece"])
    return value | {"cells": [cell for cell in value["cells"] if cell[2] == piece]}


def listed(index):
    """The tiles in index.js, as their folder, column and row."""
    for col, row, piece, tiles, *_ in index["cells"]:
        for bit in range(16):
            if tiles >> bit & 1:
                yield OUT / index["pieces"][piece], 4 * col + bit % 4, 4 * row + bit // 4


def save(path, call, raw):
    encoded = base64.b64encode(gzip.compress(raw, mtime=0)).decode()
    path.write_text(f'document.currentScript.{call}("{encoded}")\n')


def load(path):
    return gzip.decompress(base64.b64decode(re.search(r'"(.+)"', path.read_text())[1]))
