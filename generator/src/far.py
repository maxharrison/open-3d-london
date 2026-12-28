"""The far file of a cell: coarse ground, simple blocks and tree crowns, for the view from over a kilometre away.

Run it by hand to write only the far files of the last build again, from its finished tiles."""

import json
import struct
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import shapely as s
from scipy.spatial import cKDTree

from cells import (CELL, OUT, STEP, TILE, differences, index, listed, load, pack_index, pack_mesh, planes, read_area,
                   read_mesh, save)
from decks import polygonal
from sides import BAYED, WALLED
from terraces import sample
from towers import afar

# The heights of the ground in the last build, in metres from its corner.
HEIGHTS = "data/build/smoothed.npy"
# Metres between the points of the ground, how far it can differ from the finer ground at the edge of a cell, and how
# far that edge hangs down.
SPACING = 32
SLACK = .5
SKIRT = 2
# What the kinds of ground turn into. Others stay as they are.
SIMPLE = {"bus_lane": "road", "cycleway": "road", "marking": "road", "yellow_marking": "road", "crossing": "road",
          "ground": "pavement", "paved_road": "pavement", "sett_road": "pavement", "paved_cycleway": "pavement",
          "steps": "pavement", "setts": "pavement", "cobbles": "pavement",
          "plaza": "pavement", "fountain": "lake", "flowerbed": "garden"}
# Roofs with a covering are darker than their colour, by the finish in a style.
DIM = {1: .79 ** (1 / 2.2), 2: .66 ** (1 / 2.2)}
# Rings of points in the roofs that rise to one point. Others are flat at half their rise.
RINGS = {"pyramidal": 1, "hipped": 1, "dome": 4}
# A bay window and a garden wall cover less than this, in square metres.
SPECK = 4
# The style of a bare concrete frame, with the gaps between its floors as a low share of glass.
CONCRETE = 0xa8a39a, 0xa8a39a, 3.5, .3, *[0] * 9, 0x46545c, *[0] * 7, 0


def outline(triangles):
    """The area that some triangles cover."""
    flat = s.polygons(triangles[..., :2])
    try:
        whole = s.coverage_union_all(flat)
    except s.errors.GEOSException:
        whole = None
    # The waters of two docks can overlap by a centimetre.
    return whole if whole is not None and whole.is_valid else s.union_all(flat, grid_size=.01)


def coarse(shape, tolerance, smallest):
    """An outline without its narrow and small parts and its small holes."""
    shape = shape.buffer(-tolerance / 2).buffer(tolerance / 2).simplify(tolerance)
    return s.union_all([s.Polygon(p.exterior, [ring for ring in p.interiors if s.Polygon(ring).area > smallest])
                        for p in s.get_parts(shape) if p.geom_type == "Polygon" and p.area > smallest])


def within(shape, area):
    return polygonal(shape.intersection(area, grid_size=.02))


def edge_points(level):
    """Where the edge of a cell needs a point, from the heights at every metre along it."""
    at = list(range(0, CELL + 1, SPACING))
    while True:
        off = abs(level - np.interp(np.arange(CELL + 1), at, level[at]))
        gaps = [(a, b) for a, b in zip(at, at[1:]) if off[a:b + 1].max() > SLACK]
        if not gaps:
            return np.array(at)
        at = sorted({*at, *(a + int(off[a:b + 1].argmax()) for a, b in gaps)})


def with_points(ring, points):
    """A ring with the points of the cell's edges added where it runs along them."""
    result = []
    for a, b in zip(ring[:-1], ring[1:]):
        result.append(a[None])
        for axis, side in ((0, 0), (0, CELL), (1, 0), (1, CELL)):
            if a[axis] == b[axis] == side:
                along = points[axis, side]
                low, high = sorted((a[1 - axis], b[1 - axis]))
                inside = along[(along > low) & (along < high)][::1 if a[1 - axis] < b[1 - axis] else -1]
                added = np.full((len(inside), 2), float(side))
                added[:, 1 - axis] = inside
                result.append(added)
    return np.concatenate([*result, ring[-1:]])


def triangles(area, points):
    """Triangles over an area, with points on a grid and on the edges of the cell."""
    at = np.arange(0, CELL, 2 * SPACING)
    x, y = (axis.ravel() for axis in np.meshgrid(at, at))
    boxes = s.box(x, y, x + 2 * SPACING, y + 2 * SPACING)
    parts = s.get_parts(s.get_parts(s.intersection(boxes, area, grid_size=.02)))
    parts = [p for p in parts if p.geom_type == "Polygon" and p.area > .1]
    parts = [s.Polygon(*(lambda shell, *holes: (shell, holes))(
        *(with_points(np.asarray(ring.coords), points) for ring in (p.exterior, *p.interiors)))) for p in parts]
    faces = s.get_parts(s.constrained_delaunay_triangles(np.array(parts, dtype=object))) if parts else []
    return s.get_coordinates(faces).reshape(-1, 4, 2)[:, :3]


def ground(tiles, kinds, height):
    """The ground part. tiles holds the groups of each 8 m tile, in metres from the corner of the cell, and height
    gives the level of the street at a point."""
    names = [*kinds]
    shapes, over = {}, {"road": [], "pavement": []}
    level = 0
    for groups in tiles:
        for i, group in enumerate(groups):
            kind, deck = names[i % len(names)], i >= len(names)
            if not len(group) or kind in ("kerb", "structure"):
                continue
            simple = SIMPLE.get(kind, kind)
            if deck:
                over["road" if simple == "road" else "pavement"].append(group)
                continue
            if kind == "river":
                level = float(group[0, 0, 2])
            shapes.setdefault(simple, []).append(outline(group))
    shapes = {kind: s.union_all(parts, grid_size=.01) for kind, parts in shapes.items()}
    river = shapes.pop("river", s.Polygon())
    cell = s.box(0, 0, CELL, CELL)
    land = s.union_all(list(shapes.values()), grid_size=.01).buffer(.3, join_style="mitre")
    # Rounding off its corners must not cut into the edge of the cell.
    left = within(coarse(land.union(land.buffer(5).difference(cell)), 1, 2000), cell)
    result = {kind: [] for kind in names}
    points = {}
    for axis in (0, 1):
        for side in (0, CELL):
            xy = np.full((CELL + 1, 2), float(side))
            xy[:, 1 - axis] = np.arange(CELL + 1)
            along = height(xy)
            points[axis, side] = edge_points(along)
            points[axis, side, "level"] = along[points[axis, side]]

    def lifted(flat):
        z = height(flat)
        for axis in (0, 1):
            for side in (0, CELL):
                on = flat[..., axis] == side
                z[on] = np.interp(flat[on][:, 1 - axis], points[axis, side], points[axis, side, "level"])
        return np.dstack((flat, z))

    covers = sorted(set(shapes) - {"pavement", "road"}, key=lambda kind: (kind != "lake", kind))
    for kind in [*covers, "road", "pavement"]:
        shape = shapes.get(kind, s.Polygon())
        # As for the land, rounding off the corners must not pull the shape back from the edge of the cell.
        whole = shape.union(shape.buffer(5).difference(cell))
        if kind in ("grass", "garden", "scrub"):
            # Lawns reach up to the paths, or a pale edge of pavement stays between them.
            whole = whole.buffer(.8)
        area = left if kind == "pavement" else within(coarse(whole, 1 if kind == "asphalt_path" else 2, 60), left)
        left = polygonal(left.difference(area, grid_size=.02))
        if area.area:
            result[kind].append(lifted(triangles(area, points)))
    if river.area:
        flat = triangles(within(coarse(river.union(river.buffer(5).difference(cell)), 1, 100), cell), points)
        result["river"].append(np.dstack((flat, np.full(flat.shape[:2], level))))
    # The land ends at a wall above the river.
    near = river.buffer(4)
    s.prepare(near)
    for kind, groups in result.items():
        for group in list(groups):
            a, b = edges(group)
            low = [0, 0, SKIRT]
            for axis in (0, 1):
                for side in (0, CELL):
                    on = (a[:, axis] == side) & (b[:, axis] == side)
                    groups.append(hanging(a[on], b[on], a[on] - low, b[on] - low))
            if kind != "river" and river.area:
                on = s.contains_xy(near, *a[:, :2].T) & s.contains_xy(near, *b[:, :2].T)
                foot = [1, 1, 0] * a[on] + [0, 0, level - 1], [1, 1, 0] * b[on] + [0, 0, level - 1]
                result["structure"].append(hanging(a[on], b[on], *foot))
    empty = np.empty((0, 3, 3))
    raised = {kind: [] for kind in names}
    if over["road"] or over["pavement"]:
        top = np.concatenate(over["road"] + over["pavement"])
        whole = coarse(outline(top), 1, 20)
        road = within(coarse(outline(np.concatenate(over["road"])), 1, 20), whole) if over["road"] else s.Polygon()
        for kind, area in (("road", road), ("pavement", polygonal(whole.difference(road, grid_size=.02)))):
            flat = s.get_coordinates(s.get_parts(s.constrained_delaunay_triangles(area.segmentize(SPACING / 2))))
            flat = flat.reshape(-1, 4, 2)[:, :3]
            if len(flat):
                raised[kind].append(np.dstack((flat, levels(top, flat))))
        a, b = edges(np.concatenate([empty, *raised["road"], *raised["pavement"]]))
        raised["structure"].append(hanging(a, b, a - [0, 0, SKIRT / 2], b - [0, 0, SKIRT / 2]))
    # The groups of a tile are those of the ground and then those of the decks.
    groups = [np.concatenate([empty, *part[kind]]) for part in (result, raised) for kind in names]
    corners = np.rint((np.concatenate(groups) - [CELL / 2, CELL / 2, 0]) * STEP).astype(np.int64)
    vertices, index = np.unique(corners.reshape(-1, 3), axis=0, return_inverse=True)
    return pack_mesh([3 * len(group) for group in groups], vertices, index.ravel())


def edges(group):
    """Both ends of the sides that only one triangle has."""
    corners = np.rint(group * STEP).astype(np.int64)
    a, b = corners.reshape(-1, 3), np.roll(corners, -1, axis=1).reshape(-1, 3)
    swap = (a[:, 0] > b[:, 0]) | (a[:, 0] == b[:, 0]) & (a[:, 1] > b[:, 1])
    sides = np.where(swap[:, None], np.hstack((b, a)), np.hstack((a, b)))
    _, first, count = np.unique(sides, axis=0, return_index=True, return_counts=True)
    first = first[count == 1]
    return a[first] / STEP, b[first] / STEP


def hanging(a, b, low_a, low_b):
    """Upright faces from the lines between a and b down to those between low_a and low_b."""
    return np.concatenate([np.stack([b, a, low_a], axis=1), np.stack([b, low_a, low_b], axis=1)])


def levels(group, points):
    """The height of the nearest corner of some triangles at each point."""
    corners = group.reshape(-1, 3)
    return corners[cKDTree(corners[:, :2]).query(points)[1], 2]


def blocks(rows, styles, facades):
    """The rows of a cell as simple blocks, with the counts of their vertices, indices and indices of large ones."""
    groups = {}
    for row in rows:
        shell, *holes = (np.reshape(ring, (-1, 2)) for ring in row[0])
        # From afar nobody sees a bay window or a garden wall. The walls of a real building can have the same order.
        if row[8] in (BAYED, WALLED) and s.Polygon(shell).area < SPECK:
            continue
        style = styles[row[5]]
        wall, glass = abs(style[0]), min(250, round(255 * window_share(row, style, facades)))
        if style[20]:
            wall, glass = style[13], 255
        tower = row[7] >= 0 and facades[row[7]][8:]
        if tower:
            wall, glass = afar(style, *tower)
        dim = DIM.get(style[21], 1)
        roof = [round((abs(style[1]) >> shift & 255) * dim) for shift in (16, 8, 0)]
        kind, rise, angle, glazed = (row[11:15] + [None, 0, 0, 0][len(row[11:15]):])
        leaning = rise > 3 and kind == "skillion"
        pointed = kind in RINGS and rise > 3 and np.ptp(shell, axis=0).min() > 8 or leaning
        top = row[2] - (rise if pointed else rise / 2)
        if glazed:
            roof = [style[13] >> shift & 255 for shift in (16, 8, 0)]
        shape = s.Polygon(shell, [hole for hole in holes if s.Polygon(hole).area > 60]).buffer(0)
        # A leaning roof falls along this direction, from the first distance to the second.
        way = np.array([np.cos(angle), np.sin(angle)])
        slope = (way, (shell @ way).min(), (shell @ way).max()) if leaning else None
        tip = row[2] if pointed else top
        entry = (shape, row[1], top, tip, wall, glass, (*roof, 255 * bool(glazed)), slope, RINGS.get(kind),
                 painted(row, styles, facades, (wall, glass)), row[1] - row[3] > 3)
        # Only neighbours of about the same height and colour can become one block.
        key = len(groups) if pointed else (round(top), glass // 64, *(wall >> shift & 192 for shift in (16, 8, 0)))
        groups.setdefault(("pointed", key) if pointed else key, []).append(entry)
    found = []
    for entries in groups.values():
        whole = s.union_all([entry[0].buffer(.05, join_style="mitre") for entry in entries])
        for part in s.get_parts(whole):
            simple = part.simplify(min(1, part.area ** .5 / 8))
            own = [entry for entry in entries if entry[0].intersects(part)]
            if simple.geom_type != "Polygon" or not own:
                continue
            bottom = min(entry[1] for entry in own)
            # A small part shows where it is tall, or where it is one of many above each other, such as in a leg.
            side = simple.length / 2 * (max(entry[3] for entry in own) - bottom)
            if simple.area < 12 and side < 60 and not (simple.area > 3 and any(entry[-1] for entry in own)):
                continue
            largest = max(own, key=lambda entry: entry[0].area)
            walls = [edge for entry in own for edge in entry[-2]]
            found.append((simple, bottom, *largest[2:-2], walls))

    def large(block):
        x0, y0, x1, y1 = block[0].bounds
        return block[3] - block[1] > 12 or max(x1 - x0, y1 - y0) > 40
    found.sort(key=lambda block: (not large(block), -block[0].area * (block[3] - block[1])))
    corners, colours, index, first = [], [], [], 0

    def add(points, colour):
        start = len(corners)
        corners.extend(points)
        colours.extend([colour] * len(points))
        return start
    beside = s.STRtree([block[0] for block in found])
    tops, bottoms = (np.array([block[i] for block in found]) for i in (2, 1))
    for block in found:
        shape, bottom, top, tip, _, _, roof, slope, rings, walls = block
        lines, paints = s.linestrings([edge[0] for edge in walls]), [edge[1] for edge in walls]

        def height(xy):
            if slope is None:
                return np.full(len(xy), top)
            way, low, high = slope
            return top + (tip - top) * ((high - xy @ way) / (high - low)).clip(0, 1)
        shape = s.orient_polygons(shape, exterior_cw=False)
        for ring in s.get_rings(shape):
            xy = s.get_coordinates(ring)
            out = np.diff(xy, axis=0)[:, ::-1] * [1, -1]
            out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), .01)
            i, k = beside.query(s.points((xy[:-1] + xy[1:]) / 2 + out), predicate="within")
            level = height(xy)
            hidden = set(i[(tops[k] >= np.maximum(level[i], level[i + 1]) - .5) & (bottoms[k] <= bottom + 1)].tolist())
            for i, (a, b) in enumerate(zip(xy[:-1], xy[1:])):
                # A taller neighbour hides the wall.
                if i in hidden:
                    continue
                # The paint of the nearest wall of the buildings in the block.
                wall, glass = paints[s.distance(lines, s.Point((a + b) / 2)).argmin()]
                paint = (wall >> 16 & 255, wall >> 8 & 255, wall & 255, glass)
                k = add([(*a, bottom), (*b, bottom), (*b, level[i + 1]), (*a, level[i])], paint)
                index.extend((k, k + 2, k + 1, k, k + 3, k + 2))
        if tip > top and slope is None:
            # A pointed roof is a cone over the outline, and a dome has rings that get smaller towards the top.
            xy = s.get_coordinates(shape.exterior)[:-1]
            middle = s.get_coordinates(shape.representative_point())[0]
            turn = np.arange(rings) * np.pi / 2 / rings
            k = add([(*p, top + (tip - top) * np.sin(angle)) for angle in turn
                     for p in middle + (xy - middle) * np.cos(angle)] + [(*middle, tip)], roof)
            n = len(xy)
            for ring in range(k, k + n * (rings - 1), n):
                index.extend(i for j in range(n) for a, b in [(ring + j, ring + (j + 1) % n)]
                             for i in (a, a + n, b, b, a + n, b + n))
            last = k + n * (rings - 1)
            index.extend(i for j in range(n) for i in (last + j, last + n, last + (j + 1) % n))
        else:
            faces = s.get_coordinates(s.orient_polygons(s.get_parts(s.constrained_delaunay_triangles(shape)),
                                                        exterior_cw=False)).reshape(-1, 4, 2)[:, :3]
            flat, inverse = np.unique(faces.reshape(-1, 2), axis=0, return_inverse=True)
            k = add(np.column_stack((flat, height(flat))).tolist(), roof)
            index.extend((k + inverse.reshape(-1, 3)[:, [0, 2, 1]]).ravel().tolist())
        if large(block):
            first = len(index)
    vertices = np.rint((np.reshape(corners, (-1, 3)) - [CELL / 2, CELL / 2, 0]) * STEP).astype(np.int64)
    raw = b"".join(differences(axis, 2) for axis in vertices.T)
    raw += b"".join(planes(channel, 1) for channel in np.reshape(colours, (-1, 4)).T)
    return (len(vertices), len(index), first), raw + pack_index(index, len(vertices))


def painted(row, styles, facades, front):
    """The walls of a row with their paint and share of glass. Backs and sides have a style of their own, and a side
    has no windows. A tower is the same all round."""
    paint = {"f": front, "": front}
    if row[7] >= 0 and len(facades[row[7]]) == 8:
        number, floors, *_ = facades[row[7]]
        back = styles[number]
        bay, across, high = back[2:5]
        share = sum(part * min((.6 * bay if width > bay else width * across) / bay, 1) * height * high
                    for part, width, height, *_ in floors[1:])
        paint["b"] = abs(back[0]), min(250, round(255 * share))
        paint["p"] = abs(back[0]), 0
    edges, sides = [], row[8] or ""
    for ring in row[0]:
        points = np.reshape(ring, (-1, 2))
        edges += zip(points, np.roll(points, -1, axis=0))
    return [(edge, paint.get(sides[i:i + 1], front)) for i, edge in enumerate(edges)]


def window_share(row, style, facades):
    """The share of glass in a wall. The floors of a facade have shares of its height, and their windows shares of
    the floor."""
    if row[7] < 0:
        return min(style[3], 1)
    return sum(share * min(width / style[2], 1) * height for share, width, height, *_ in facades[row[7]][1])


def crowns(trees):
    """The trees of a cell, tallest first."""
    x, z, seed, base = (np.array([tree[i] for tree in trees], dtype=float) for i in range(4))
    tall = 5.5 + 8 * abs(np.sin(seed * .017))
    wide = np.array([tree[5] if len(tree) > 5 else np.nan for tree in trees])
    height = np.array([tree[4] if len(tree) > 5 else np.nan for tree in trees])
    height = np.where(np.isnan(height), tall, height)
    wide = np.where(np.isnan(wide), height * (.23 + .11 * abs(np.cos(seed))) * 1.16, wide)
    order = np.argsort(-height, kind="stable")
    return b"".join(planes(np.rint(values[order]), width) for values, width in (
        ((x * 10).clip(0, 65535), 2), ((z * 10).clip(0, 65535), 2), (base * 10, 2), ((height * 5).clip(0, 255), 1),
        ((wide * 10).clip(0, 255), 1), (seed % 256, 1)))


def far_file(tiles, kinds, height, rows, styles, facades, trees):
    soil = ground(tiles, kinds, height)
    counts, built = blocks(rows, styles, facades)
    return struct.pack("<5I", len(soil), *counts, len(trees)) + soil + built + crowns(trees)


def write_far(folder, cell, tiles, kinds, corner, near, hidden, frames=()):
    """Write the far file of a cell from its 8 m tiles and what its near file holds. hidden has the numbers of the rows
    that a model replaces from far away as well, and frames the bare floors that sites.py found. Return the ground of
    the tiles, from the corner of the cell."""
    heights = np.load(HEIGHTS, mmap_mode="r")
    groups = []
    for col, row in tiles:
        soil, _ = read_mesh(load(folder / f"{col}_{row}_8.js"), 2 * len(kinds))
        groups.append([group / 100 + [(col - 4 * cell[0]) * TILE, (row - 4 * cell[1]) * TILE, 0] for group in soil])

    def height(xy):
        return sample(heights, xy + np.multiply(cell, CELL) - corner).astype(float)
    styles, rows, _, facades, *_, trees = near
    seen = [row for number, row in enumerate(rows) if number not in hidden]
    # The bare floors of a building that is going up are a block of concrete from afar.
    seen += [[[ring], low, high, base, 1, len(styles), 0, -1, "", high - low, 0] for ring, base, low, high in frames]
    styles = [*styles, CONCRETE]
    save(folder / f"far_{cell[0]}_{cell[1]}.js", "far", far_file(groups, kinds, height, seen, styles, facades, trees))
    return groups


def main():
    pages, corner = index(), np.array(read_area()["corner"])
    tiles, hidden = defaultdict(list), defaultdict(set)
    for folder, col, row in listed(pages):
        tiles[col // 4, row // 4].append((col, row))
    text = (OUT / "models.js").read_text()
    for model in json.loads(text[text.index("(") + 1:text.rindex(")")]):
        for name, rows in model[9].items() if model[8] else ():
            hidden[tuple(map(int, name.split("_")))].update(rows)
    with ProcessPoolExecutor() as pool:
        jobs = [pool.submit(write_far, folder, cell, own, pages["kinds"], corner,
                            json.loads(load(folder / f"near_{cell[0]}_{cell[1]}.js")), hidden[cell])
                for cell, own in sorted(tiles.items())]
        for job in jobs:
            job.result()
    print(f"{len(jobs)} far files written")


if __name__ == "__main__":
    main()
