"""Put real houses into a finished map: the models of each square of 96 m in one file, and plain houses as rows.

It reads houses.json of each folder in overrides/places that has one, and finds each building in the tiles by its outline.
Run it in the folder above out/, after all else that writes tiles. Running it again gives the same files. PIECES.md
describes them, and overrides/docs/FRONTS.md says how houses.json comes about."""

import json
import struct
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as s

from building_styles import BASES, TOPS, colour
from cells import CELL, ORIGIN, OUT, cell_of, index, load, pack_mesh, save

PLACES = Path(__file__).resolve().parents[2] / "overrides/places"
SQUARE = 96
# Points in a pack count from its middle, in steps of 4 mm.
STEP = 250
# This share of a building in the tiles lies in the outline of its house.
INSIDE = .9
# The bends at which the page begins another front, see wallRuns() in viewer/src/buildings.js.
STRAIGHT = .97
# A wall belongs to a front when it lies this near to its line, in metres.
BESIDE = .5
# Numbers of the wall scans, the heads of windows, what stands round them, and the materials of models with a finish.
SCANS = {"brick": 1, "stone": 2, "render": 4}
HEADS = {"square": 0, "arch": 1, "segment": 3}
TRIMS = {"none": 0, "brick": 0, "flat": 1, "hood": 2}
FINISHES = {"glass": 255, "lamp": 60}
# The roofs of models: their material, the number of their scan, and the height above the house from which a face that looks up is one.
ROOF, TILED, ABOVE = "slate", 5, 2.5
# The modellers and readers write brick darker and redder than in the photo, as their guides ask, and the map darkens it again in the
# shade. 270 brick fronts beside their photos gave this gain in linear light, which falls for light brick, and this share of grey.
# They leave the hue of yellow, brown and grey brick as it is. Red brick would turn pink in the sun. So its green rises by this share
# of how red it is.
GAIN, FALL, GREY, ORANGE, LUMINANCE = 2.1, 1.9, .22, .05, (.2126, .7152, .0722)
# The plain windows at the back: about so far from one to the next, their greatest width, the wall that each needs round it, and their
# paint and glass as in a pack. The floors where a house has no others: height, width and height of the window, and its sill.
BAY, WIDE, ROUND = 2.8, 1.1, .25
# A shorter wall beside a front is its corner.
CORNER = 6.5
SASH, GLASS = [52000, 50200, 46000, 153, 0, 0, 0], [18000, 23700, 27000, 25, 76, 255, 0]
FLOORS = [[3.2, WIDE, 1.5, .9]] * 8


def read(path):
    text = path.read_text()
    return json.loads(text[text.index("(") + 1:text.rindex(")")])


def packed(tiles, found):
    """The houses of all packs, as (name, rows of the buildings that they replace by cell)."""
    for x, y, piece, _ in found.get("packs", ()):
        raw = load(tiles / found["pieces"][piece] / f"pack_{x}_{y}.js")
        size = struct.unpack("<I", raw[:4])[0]
        for name, _, rows, *_ in json.loads(raw[4:4 + size])["houses"]:
            yield name, rows


class Cell:
    """The near file of a cell. Its styles and facades are values while it changes, and not numbers."""
    def __init__(self, path, name):
        self.path, self.name = path, name
        self.near = json.loads(load(path))
        col, row = map(int, name.split("_"))
        self.corner = ORIGIN + np.multiply((col, row), CELL) * [1, -1]
        rings = [[np.reshape(ring, (-1, 2)) * [1, -1] + self.corner for ring in row[0]] for row in self.near[1]]
        self.shapes = [s.Polygon(ring[0], ring[1:]).buffer(0) for ring in rings]
        self.tree = s.STRtree(self.shapes)
        self.changed = {}

    def walls(self, at):
        """The outline of a building, and its walls with their sides: f for a front, p beside a neighbour."""
        row = self.near[1][at]
        rings = [np.reshape(ring, (-1, 2)) * [1, -1] + self.corner for ring in row[0]]
        ends = [(a, b) for ring in rings for a, b in zip(ring, np.roll(ring, -1, axis=0))]
        return self.shapes[at], [(*pair, side) for pair, side in zip(ends, row[8] or "f" * len(ends))]

    def write(self):
        """Save the changed rows. Styles and facades that nothing uses any more go from the end of their lists, so that
        another run comes to the same numbers."""
        styles, rows, _, facades, *_ = self.near
        kept = [row for number, row in enumerate(rows) if number not in self.changed]
        used = {row[7] for row in kept if row[7] >= 0}
        while facades and len(facades) - 1 not in used:
            facades.pop()
        used = {row[5] for row in kept} | {facade[0] for facade in facades} | {back for _, _, back in self.changed.values()}
        while len(styles) - 1 not in used:
            styles.pop()

        def number(pool, value):
            if value not in pool:
                pool.append(value)
            return pool.index(value)
        for at, (style, facade, back) in sorted(self.changed.items()):
            rows[at][5] = number(styles, style)
            rows[at][7] = number(facades, [back, *facade])
        save(self.path, "near", json.dumps(self.near, separators=(",", ":"), ensure_ascii=False).encode())


def brick(linear):
    """The colour of brick in the map, from the one that somebody wrote."""
    red, green, blue = linear
    light = np.dot(linear, LUMINANCE)
    reddish = max(0, red - green - 2 * (green - blue))
    return np.minimum(GAIN / (1 + FALL * light) * np.array([red + GREY * (light - red), green + GREY * (light - green) + ORANGE * reddish,
                                       blue + GREY * (green - blue)]), 1)


def paint(value, scan=0):
    if scan != SCANS["brick"]:
        return colour(value)
    rgb = np.array([int(value[at:at + 2], 16) for at in (1, 3, 5)]) / 255
    linear = brick(np.where(rgb > .04045, ((rgb + .055) / 1.055) ** 2.4, rgb / 12.92))
    red, green, blue = np.rint(255 * np.where(linear > .0031308, 1.055 * linear ** (1 / 2.4) - .055, 12.92 * linear)).astype(int).tolist()
    return colour(f"#{red:02x}{green:02x}{blue:02x}")


def runs(ring, sides):
    """The fronts of a ring as the page counts them: lists of walls, from the first corner on."""
    ways = np.roll(ring, -1, axis=0) - ring
    ways /= np.maximum(np.linalg.norm(ways, axis=1), 1e-9)[:, None]
    corner = [ways[i] @ ways[i - 1] < STRAIGHT or sides[i] != sides[i - 1] for i in range(len(ring))]
    start, found = max(0, next((i for i, turns in enumerate(corner) if turns), 0)), []
    for j in range(len(ring)):
        i = (start + j) % len(ring)
        if not j or corner[i]:
            found.append([])
        found[-1].append(i)
    return [walls for walls in found if sides[walls[0]] == "f"]


def dress(cell, at, house):
    """Give a row of the near file the height, the colours, the floors and the windows of a real house."""
    styles, rows, _, facades, doors, _, _ = cell.near
    row, look = rows[at], house["front"]
    rise = row[12] if len(row) > 12 else 0
    style, old = list(styles[row[5]]), facades[row[7]]
    scan = SCANS[look["material"]]
    cornice, floors, count = look["cornice"], look["floors"], len(look["floors"])
    tall = sum(floor[0] for floor in floors)
    row[2], row[4], row[9] = round(row[3] + tall + cornice + rise, 2), count, round(tall, 2)
    style[0], style[19], style[7:9], style[14] = paint(look["colour"], scan), scan, look["panes"], paint(look["frame"])
    style[11], style[12] = TOPS.index("cornice" if cornice > .35 else "parapet"), cornice
    facade = [[[round(high / tall, 4), wide, round(window / high, 3), round(sill / high, 3), HEADS[head]]
               for high, wide, window, sill, head in floors],
              *old[2:3], [[count, .3 if cornice > .35 else .1, cornice, 0]],
              [[TRIMS[kind], paint(trim or "#e6e2d8")] for kind, trim in look["trims"]], *old[5:8], 0]
    rings = [np.reshape(ring, (-1, 2)) for ring in row[0]]
    sides = list(row[8] or "f" * sum(map(len, rings)))

    # The walls along each front of the house. The ring runs from right to left as seen from the street.
    fronts = [{**front, **{end: (np.array(front[end]) - cell.corner) * [1, -1] for end in ("left", "right")}} for front in look["fronts"]]
    walls, number = [], 0
    for ring in rings:
        for a, b in zip(ring, np.roll(ring, -1, axis=0)):
            for front in fronts:
                line = s.LineString([front["left"], front["right"]])
                if np.linalg.norm(b - a) > .05 and all(line.distance(s.Point(point)) < BESIDE for point in (a, b)):
                    sides[number] = "f"
            walls.append((number, a, b))
            number += 1
    row[8] = "".join(sides)
    numbers, placed, first = [], [], 0
    for ring in rings:
        for run in runs(ring, sides[first:first + len(ring)]):
            end = walls[first + run[-1]][2]
            begin, metres = walls[first + run[0]][1], sum(np.linalg.norm(walls[first + i][2] - walls[first + i][1]) for i in run)
            way = (begin - end) / max(np.linalg.norm(begin - end), 1e-9)
            middle = s.Point((begin + end) / 2)
            front = min(fronts, key=lambda front: s.LineString([front["left"], front["right"]]).distance(middle))
            if s.LineString([front["left"], front["right"]]).distance(middle) > BESIDE or not front["count"]:
                numbers.append([0, 0, 0])
                continue
            shift = float((front["left"] - end) @ way)
            numbers.append([round(front["first"] + shift, 2), front["step"], front["count"]])
            for along, wide, high, kind, tint, foot in front.get("doors", ()):
                # From the left of the front to the wall where the door is, and along that in the direction of the ring.
                left = metres - along - shift
                for i in run:
                    _, a, b = walls[first + i]
                    if 0 <= left <= np.linalg.norm(b - a):
                        placed.append([first + i, round(left, 2), wide, high, kind, paint(tint), 0, 0, foot])
                    left -= np.linalg.norm(b - a)
        first += len(ring)
    facade.append(numbers)
    if ground := look.get("ground"):
        own = ground["colour"] != look["colour"]
        kind = BASES.index("shopfront" if ground["shop"] else "rusticated" if own else "plinth")
        facade[1] = [kind, paint(ground["colour"]) if own or ground["shop"] else -1, 0 if ground["shop"] else 4, 0, ground["stall"]]
        sign, awning = ground["sign"], ground["awning"]
        row[10] = [-1, paint(sign) if sign else -1, paint(awning) if awning else -1, -1] if sign or awning else 0
        doors[str(at)] = placed
        if not placed:
            del doors[str(at)]
    cell.changed[at] = style, facade, old[0]


def parts(path):
    """The materials of a GLB with their triangles."""
    raw = path.read_bytes()
    size = int.from_bytes(raw[12:16], "little")
    gltf, data = json.loads(raw[20:20 + size]), raw[28 + size:]

    def values(number, kind):
        accessor = gltf["accessors"][number]
        start = gltf["bufferViews"][accessor["bufferView"]].get("byteOffset", 0) + accessor.get("byteOffset", 0)
        return np.frombuffer(data, kind, accessor["count"] * (3 if accessor["type"] == "VEC3" else 1), start)
    for part in (part for mesh in gltf["meshes"] for part in mesh["primitives"]):
        if "NORMAL" in part["attributes"]:
            sys.exit(f"{path} has normals, and a pack has only flat faces")
        material = gltf["materials"][part["material"]]
        look, name = material["pbrMetallicRoughness"], material["name"]
        corners = values(part["attributes"]["POSITION"], "<f4").reshape(-1, 3)[
            values(part["indices"], "<u2" if gltf["accessors"][part["indices"]]["componentType"] == 5123 else "<u4")]
        rgb = look["baseColorFactor"][:3]
        yield name, [*(round(float(c) * 65535) for c in (brick(rgb) if name.startswith("brick") else rgb)), round(look["roughnessFactor"] * 255),
                     round(look["metallicFactor"] * 255), FINISHES.get(name, 0),
                     {"brick": 1, "stone": 2, "stucco": 4}.get(name, 0)], corners.reshape(-1, 3, 3).astype(float)


def roofed(drawn):
    """The parts of a model, with its roofs as parts of their own."""
    for name, look, corners in drawn:
        if name.split(":")[0] != ROOF:
            yield name, look, corners
            continue
        normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
        above = (normals[:, 1] > .3 * np.linalg.norm(normals, axis=1)) & (corners[..., 1].min(1) > ABOVE)
        for chosen, scan in ((~above, look[6]), (above, TILED)):
            if chosen.any():
                yield name, [*look[:6], scan], corners[chosen]


def backs(house, shapes, drawn):
    """Plain windows, as parts like those of a model, for the walls of a house that no photo shows. shapes has the outline and the walls
    of each of its buildings in the map, and drawn is what its model has."""
    shown = [s.LineString(ends).buffer(BESIDE) for ends in house["shown"]]
    corners = np.concatenate([part[2] for part in drawn])
    wall = np.concatenate([np.full(len(part[2]), part[1][6] > 0) for part in drawn])
    ground = np.stack([corners[..., 0], -corners[..., 2]], -1) + house["origin"][:2]
    normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    sizes = np.maximum(np.linalg.norm(normals, axis=1), 1e-9)
    frames, panes = [], []
    for outline, walls in shapes:
        for a, b, side in walls:
            length, line = np.linalg.norm(b - a), s.LineString([a, b])
            if side == "p" or length < WIDE + 2 * ROUND or any(front.contains(line) for front in shown):
                continue
            # The corner of a front is in its photo.
            if side == "f" and length < CORNER and any(front.intersects(line) for front in shown):
                continue
            way = (b - a) / length
            out = np.array([way[1], -way[0]])
            if outline.contains(s.Point((a + b) / 2 + .1 * out)):
                a, b, way, out = b, a, -way, -out
            along, depth, up = (ground - a) @ way, (ground - a) @ out, corners[..., 1]
            near = (depth.min(1) > -.3) & (depth.max(1) < .6) & (along.max(1) > 0) & (along.min(1) < length)
            flat = near & wall & (normals[:, [0, 2]] @ (out * [1, -1]) > .99 * sizes) & (depth.max(1) < .3)
            if not flat.any():
                continue
            level = depth[flat].mean(1)[sizes[flat].argmax()]
            face = flat & (np.abs(depth.mean(1) - level) < .02)
            flatten = lambda chosen: s.union_all([s.Polygon(points).buffer(.005) for points in np.stack([along, up], -1)[chosen]])
            free = flatten(face).difference(flatten(near & (depth.max(1) > level + .02)))
            count, foot = max(1, round(length / BAY)), 0
            for number, (high, wide, tall, sill, *_) in enumerate((house["front"] or {"floors": FLOORS})["floors"]):
                wide, tall, sill = (min(wide, WIDE), tall, sill) if number else (WIDE, 1.3, 1)
                for k in range(count):
                    middle, low = (k + .5) * length / count, foot + sill
                    if free.contains(s.box(middle - wide / 2 - ROUND, low - ROUND, middle + wide / 2 + ROUND, low + tall + ROUND)):
                        half = tall / 2
                        for faces, off, x, y0, y1 in ((frames, .012, wide / 2, low, low + tall), (panes, .024, wide / 2 - .07, low + .07, low + half - .03),
                                                      (panes, .024, wide / 2 - .07, low + half + .03, low + tall - .07)):
                            left, right = (a + way * (middle + sign * x) + out * (level + off) - house["origin"][:2] for sign in (-1, 1))
                            one, two, three, four = ([e, y, -n] for (e, n), y in ((left, y0), (right, y0), (right, y1), (left, y1)))
                            faces += [[one, two, three], [one, three, four]]
                foot += high
    return [(name, look, np.array(faces)) for name, look, faces in (("sash", SASH, frames), ("glass", GLASS, panes)) if faces]


def pack(houses, middle):
    """The bytes of a pack. All that is solid comes first, house by house, and then the clear glass in the same order."""
    materials, points, faces, listed, clear = [], [], [], [], []
    for house, rows, shapes in houses:
        shift = np.array([house["origin"][0], house["base"], -house["origin"][1]]) - middle
        row = [house["key"], house["name"], rows, [[*((np.array(wall[:2]) - ORIGIN) * [1, -1]).round(2).tolist(),
               *((np.array(wall[2:4]) - ORIGIN) * [1, -1]).round(2).tolist(), *wall[4:]] for wall in house.get("barriers", ())], [], []]
        drawn = list(parts(house["path"]))
        for name, look, corners in [*roofed(drawn), *backs(house, shapes, drawn)]:
            normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
            sizes = np.linalg.norm(normals, axis=1)
            whole = np.rint((corners + shift) * STEP).astype(int)
            # What is thinner than a step is nothing.
            kept = (sizes > 1e-9) & (np.abs(np.cross(whole[:, 1] - whole[:, 0], whole[:, 2] - whole[:, 0])).sum(axis=1) > 0)
            normals = np.rint(normals[kept] / sizes[kept, None] * 127).astype(int)
            if look not in materials:
                materials.append(look)
            row[5 if name == "clear" else 4].append([materials.index(look), 3 * int(kept.sum())])
            (clear if name == "clear" else faces).append((whole[kept], normals))
        listed.append(row)
    sizes, index, start = [], [], 0
    for corners, normals in faces + clear:
        sizes.append(3 * len(corners))
        table = np.concatenate([corners.reshape(-1, 3), np.repeat(normals, 3, axis=0)], axis=1)
        # A corner that flat faces of one plane share is there once. Keep the order in which they come.
        _, first, again = np.unique(table, axis=0, return_index=True, return_inverse=True)
        order = np.argsort(first)
        points.append(table[first[order]])
        index.append(np.argsort(order)[again.reshape(-1)] + start)
        start += len(first)
    points = np.concatenate(points)
    if np.abs(points[:, :3]).max() >= 2**15:
        sys.exit("A house reaches too far out of its square")
    head = json.dumps({"materials": materials, "houses": listed}, separators=(",", ":"), ensure_ascii=False).encode()
    # As in the tiles: x, then z, then the height. The normals follow in one byte for each number.
    mesh = pack_mesh([sum(sizes[:len(faces)]), sum(sizes[len(faces):])], points[:, [0, 2, 1]], np.concatenate(index))
    return struct.pack("<I", len(head)) + head + mesh + points[:, 3:].T.astype("i1").tobytes()


def main():
    found = index(True)
    folders = {(col, row): (piece, OUT / found["pieces"][piece]) for col, row, piece, *_ in found["cells"]}
    hidden = {(cell, number) for model in read(OUT / "models.js") for cell, numbers in model[9].items() for number in numbers}
    cells, rows = {}, defaultdict(list)
    houses = [house | {"path": path.parent / house["model"] if house["model"] else None}
              for path in sorted(PLACES.glob("*/houses.json")) for house in json.loads(path.read_text())["houses"]
              if cell_of(house["origin"]) in folders]
    plans = [s.Polygon(house["plan"]) for house in houses]
    for number, plan in enumerate(plans):
        west, south, east, north = plan.bounds
        (left, top), (right, low) = (np.floor((np.array(xy) - ORIGIN) * [1, -1] / CELL).astype(int) for xy in ((west, north), (east, south)))
        for key in [(col, row) for col in range(left, right + 1) for row in range(top, low + 1) if (col, row) in folders]:
            if key not in cells:
                name = f"{key[0]}_{key[1]}"
                cells[key] = Cell(folders[key][1] / f"near_{name}.js", name)
            for at in cells[key].tree.query(plan, predicate="intersects"):
                shape = cells[key].shapes[at]
                shared = shape.intersection(plan).area
                if shared > INSIDE * shape.area:
                    rows[key, int(at)].append((shared / shape.union(plan).area, number))
    own = defaultdict(list)
    for (key, at), fits in sorted(rows.items()):
        # A house can stand inside the outline of another one.
        own[max(fits)[1]].append((key, at))

    squares, lost = defaultdict(list), []
    for number, house in enumerate(houses):
        mine = own[number]
        if not mine or any((cells[key].name, at) in hidden for key, at in mine):
            lost.append(f"{house['key']}: {'a model of its own stands there' if mine else 'no building has its outline'}")
            continue
        key, at = max(mine, key=lambda row: cells[row[0]].shapes[row[1]].area)
        # A way through a house cuts it into pieces of one height.
        top = cells[key].near[1][at][2]
        for cell, piece in mine if house["front"] else ():
            if cells[cell].near[1][piece][7] >= 0 and cells[cell].near[1][piece][2] == top:
                dress(cells[cell], piece, house)
        if house["path"]:
            replaced = defaultdict(list)
            for (col, row), one in mine:
                replaced[f"{col}_{row}"].append(one)
            shapes = [cells[cell].walls(piece) for cell, piece in mine]
            # The square of its middle, in the cell of its building.
            point = (np.array(plans[number].representative_point().coords[0]) - ORIGIN) * [1, -1] - np.multiply(key, CELL)
            x, y = (np.clip(point // SQUARE, 0, CELL // SQUARE - 1) + np.multiply(key, CELL // SQUARE)).astype(int).tolist()
            squares[x, y].append((house, replaced, shapes))
    for line in lost:
        print(line)
    for cell in cells.values():
        if cell.changed:
            cell.write()

    listed, size = [], 0
    for (x, y), here in sorted(squares.items()):
        piece, folder = folders[x * SQUARE // CELL, y * SQUARE // CELL]
        level = min(house["base"] for house, *_ in here)
        middle = np.array([ORIGIN[0] + (x + .5) * SQUARE, level, -ORIGIN[1] + (y + .5) * SQUARE])
        path = folder / f"pack_{x}_{y}.js"
        save(path, "pack", pack(here, middle))
        size += path.stat().st_size
        listed.append([x, y, piece, level])
    names = {OUT / found["pieces"][piece] / f"pack_{x}_{y}.js" for x, y, piece, _ in listed}
    for path in set(OUT.glob("*/pack_*.js")) - names:
        path.unlink()
    (OUT / "index.js").write_text(f"showMap({json.dumps(found | {'packs': listed}, separators=(',', ':'))})\n")
    print(f"{sum(map(len, squares.values()))} houses in {len(listed)} packs, {size / 1e3:.0f} kB, and "
          f"{sum(not house['path'] for house in houses) - sum('no building' in line for line in lost)} houses as rows")


if __name__ == "__main__":
    main()
