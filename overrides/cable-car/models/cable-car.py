"""London cable car, from Greenwich Peninsula to Royal Docks.

Everything is built in the line's own frame and turned to the map's axes at the end: x runs along
OSM way/731763350 from the South Tower to the north-east, z to the right of it, and y is the height
above Ordnance Datum. Plan angles run anticlockwise from x, as seen from above. The heights of the heads of the
towers, the roofs, the wing and the rows of wheels at the stations come from the 1 m survey.
"""
import json
import struct
from pathlib import Path

import numpy as np

from kit import Model

MATERIALS = {"steel": (0xEDEFEE, 0, .5), "grey": (0xAFB6B9, .15, .5), "dark": (0x3A3D41, .1, .6),
             "window": (0x4C5963, .2, .16), "red": (0xB8272F, 0, .5), "concrete": (0xB0AA9C, 0, .9),
             "clear": (0xA9BDBD, 0, .1), "steel:round": (0xEDEFEE, 0, .5)}
POINT = np.array([539821., 180232.])                   # the entry's position
SOUTH = np.array([539610.3, 179937.5])                 # node/2358519513
LINE = np.array([540149.2, 180688.7]) - SOUTH          # to node/2358519564
LINE /= np.linalg.norm(LINE)
# osm.json was converted without the OSTN15 grid that the map uses, which puts it 1.85 m too far east here.
SOUTH += [-1.85, -.12]
UP = np.array([0., 1., 0.])
GAUGE = 3.2                                            # from the centre line to each rope

# Towers: place on the line, height of the foot, lowest point, height of the rope at the middle, half the row of wheels.
TOWERS = {"south": (0, 5.8, -6, 85.4, 12), "north": (432.9, 5, -3, 84.8, 7), "middle": (619.2, 5.6, -3, 63.7, 6)}
# Middle of the row of wheels in front of each station, and the height of the rope there.
STATIONS = {"greenwich": (-166.8, 17, 6), "docks": (892.5, 15.3, 6)}
# Ground, underside of the platforms, underside of the roof, and how far the front is from the end of the outline in OSM.
LEVELS = {"greenwich": (5.45, 11.2, 18.75, 1), "docks": (5.6, 10.1, 17.35, 0)}
INSIDE = {name: low + 4.5 for name, (_, low, *_) in LEVELS.items()}     # the rope over the platforms
SAG = [2, 13.3, 2.6, 12]                               # of the ropes in the four spans
SAG_MIDDLE = [1.5, 6.5, 1.8, 11]                       # of the thin cable above them


# Shapes

def loft(m, name, rows, caps=True, flat=None):
    """Join closed sections into a solid that faces outwards. The sides listed in flat use the plain steel."""
    rows = np.asarray(rows, float)
    a, b = rows[:-1], rows[1:]
    c, d = np.roll(a, -1, 1), np.roll(b, -1, 1)
    sides = np.concatenate([np.stack([a, c, d], 2).reshape(-1, 3, 3), np.stack([a, d, b], 2).reshape(-1, 3, 3)])
    n = rows.shape[1]
    ends = np.array([[r[0], r[i], r[i + 1]] for r in (rows[0][::-1], rows[-1]) for i in range(1, n - 1)])
    both = np.concatenate([sides, ends]) - rows.mean((0, 1))
    turn = np.einsum("ij,ij->", both[:, 0], np.cross(both[:, 1], both[:, 2])) < 0
    side = np.tile(np.arange(n), 2 * len(a))
    for part, t in ((name, sides[~np.isin(side, flat or [])]), ("steel", sides[np.isin(side, flat or [])]),
                    ("steel" if flat else name, ends if caps else ends[:0])):
        m.add(part, t[:, ::-1] if turn else t)


def box(m, name, x0, x1, y0, y1, z0, z1, skip=()):
    """Faces for skip: 0 bottom, 1 top, 2 front (z1), 3 far end (x1), 4 back (z0), 5 near end (x0)."""
    m.hexa(name, [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0),
                  (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], skip)


def quad(m, name, a, b, c, d):
    m.add(name, [[a, b, c], [a, c, d]])


def round_(n, r, y, x=0, z=0, turn=0):
    a = np.radians(turn) + np.arange(n) * 2 * np.pi / n
    return np.stack([x + r * np.cos(a), np.full(n, y, float), z - r * np.sin(a)], 1)


def bar(m, name, a, b, w, d=None, out=UP, caps=False):
    """A square bar without ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    side = np.cross(b - a, out); side *= w / 2 / np.linalg.norm(side)
    up = np.cross(side, b - a); up *= (d or w) / 2 / np.linalg.norm(up)
    s = np.array([side + up, side - up, -side - up, -side + up])
    loft(m, name, [a + s, b + s], caps)


def tube(m, name, points, r, n=3, caps=False):
    """A line of straight pieces. Its section stays upright, because the ropes run nearly level."""
    p = np.asarray(points, float)
    t = np.gradient(p, axis=0)
    side = np.cross(t, UP); side /= np.linalg.norm(side, axis=1)[:, None]
    up = np.cross(side, t); up /= np.linalg.norm(up, axis=1)[:, None]
    a = np.radians(90 if n == 3 else 45) + np.arange(n) * 2 * np.pi / n
    loft(m, name, p[:, None] + r * (np.cos(a)[None, :, None] * side[:, None] + np.sin(a)[None, :, None] * up[:, None]), caps)


def smooth(path):
    """Give the round steel soft normals. The kit writes none, so every other face stays flat."""
    raw = path.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    doc, blob = json.loads(raw[20:20 + size]), raw[28 + size:]
    part = doc["meshes"][0]["primitives"][-1]
    def read(i, kind, width):
        a = doc["accessors"][i]
        return np.frombuffer(blob, kind, a["count"] * width, doc["bufferViews"][a["bufferView"]]["byteOffset"])
    points = read(part["attributes"]["POSITION"], "<f4", 3).reshape(-1, 3).astype(float)
    index = read(part["indices"], {5123: "<u2", 5125: "<u4"}[doc["accessors"][part["indices"]]["componentType"]], 1).reshape(-1, 3)
    a, b, c = points[index].transpose(1, 0, 2)
    normals = np.zeros_like(points)
    for corner in index.T:
        np.add.at(normals, corner, np.cross(b - a, c - a))
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    doc["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": normals.size * 4, "target": 34962})
    doc["accessors"].append({"bufferView": len(doc["bufferViews"]) - 1, "componentType": 5126, "count": len(normals), "type": "VEC3"})
    part["attributes"]["NORMAL"] = len(doc["accessors"]) - 1
    blob += normals.astype("<f4").round(3).tobytes()
    doc["buffers"][0]["byteLength"] = len(blob)
    text = json.dumps(doc, separators=(",", ":")).encode(); text += b" " * (-len(text) % 4)
    path.write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A)
                     + text + struct.pack("<II", len(blob), 0x004E4942) + blob)


# The rope

def supports():
    """Each row of wheels is an arc between the slopes of the spans beside it."""
    s = [(STATIONS["greenwich"][0], STATIONS["greenwich"][1], 6)] + [(x, c, half) for x, _, _, c, half in TOWERS.values()] \
        + [(STATIONS["docks"][0], STATIONS["docks"][1], 6)]
    slope = np.zeros((5, 2))
    slope[0, 0], slope[4, 1] = .25, -.15               # on into the stations
    for _ in range(20):
        arcs = [(x, c, half, slope[i].sum() / 2, (slope[i, 1] - slope[i, 0]) / 4 / half) for i, (x, c, half) in enumerate(s)]
        ends = [[(x + q * h, c + b * q * h + a * h * h) for q in (-1, 1)] for x, c, h, b, a in arcs]
        for i in range(4):
            (x0, y0), (x1, y1) = ends[i][1], ends[i + 1][0]
            chord = (y1 - y0) / (x1 - x0)
            slope[i, 1], slope[i + 1, 0] = chord - 4 * SAG[i] / (x1 - x0), chord + 4 * SAG[i] / (x1 - x0)
    return arcs, ends


ARCS, ENDS = supports()


def rope(x):
    for cx, c, half, b, a in ARCS:
        if abs(x - cx) <= half:
            return c + b * (x - cx) + a * (x - cx) ** 2
    for (edge, y), d, inside in ((ENDS[0][0], ENDS[0][0][0] - x, INSIDE["greenwich"]), (ENDS[-1][1], x - ENDS[-1][1][0], INSIDE["docks"])):
        if d > 0:
            return max(inside, y + (inside - y) * d / 6)
    for i in range(4):
        (x0, y0), (x1, y1) = ENDS[i][1], ENDS[i + 1][0]
        if x0 <= x <= x1:
            f = (x - x0) / (x1 - x0)
            return y0 + (y1 - y0) * f - 4 * SAG[i] * f * (1 - f)


def ropes(m, far):
    stops = [-198, -184.4] if not far else [-186]
    for i, (cx, _, half, *_) in enumerate(ARCS):
        stops += list(np.linspace(cx - half, cx + half, (2 if i in (0, 3, 4) else 3) if far else 5))
        if i < 4:
            x0, x1 = ENDS[i][1][0], ENDS[i + 1][0][0]
            stops += list(np.linspace(x0, x1, ([3, 5, 1, 4] if far else [8, 18, 7, 16])[i] + 1)[1:-1])
    stops += [911] if far else [910, 923]
    for z in (-GAUGE, GAUGE):
        tube(m, "grey" if far else "dark", [(x, rope(x), z) for x in stops], .354 if far else .07, 4 if far else 3, far)
    # The thin middle cable rests on the frames, higher than the ropes.
    ends = [(-175, 18.5)] + [(cx, c + 2.4) for cx, c, *_ in ARCS[1:4]] + [(899.8, 17.1)]
    points = [ends[0]]
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(ends, ends[1:])):
        for f in np.linspace(0, 1, ([1, 3, 1, 3] if far else [8, 18, 7, 16])[i] + 1)[1:]:
            points.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f - 4 * SAG_MIDDLE[i] * f * (1 - f)))
    tube(m, "grey" if far else "dark", [(x, y, 0) for x, y in points], .354 if far else .06, 4 if far else 3, far)


# The towers

# Radius of the skin by height above the foot, measured in 51 and 20. The slots turn 150 degrees on the way up.
SKIN = {"tall": ([0, 6, 11.7, 18.8, 26, 33.4, 40.9, 51, 59.4, 65.5], [5, 4.38, 3.68, 3.18, 2.65, 2.16, 1.8, 1.42, 1.26, 1.25]),
        "short": ([0, 6, 16, 28, 34, 40], [3.35, 2.95, 2.35, 1.8, 1.65, 1.62])}
# Each arm: height, inner and outer edge along the line, half the width.
ARMS = {"tall": [(65.5, .52, 1.43, 1.13), (69, .46, 1.75, 1.04), (72, .5, 2.12, .97), (77, 1.05, 2.9, .88),
                 (80.5, 1.75, 3.75, .82), (83, 2.3, 4.35, .7), (85.6, 2.9, 4.9, .55)],
        "short": [(40, .66, 1.84, 1.47), (44, .4, 2.15, 1.25), (48, .62, 2.8, 1.1), (53, 1.45, 3.8, .98),
                  (59, 2.55, 5.15, .84), (62.2, 3.05, 5.75, .72)]}
RISE = {"tall": 83, "short": 61.5}                     # from the foot to the rope in these numbers, stretched to each tower
BANDS = np.array([5.5, 11.6, 17.4, 22.8, 27.9, 32.6, 37, 41.1, 44.9, 48.5, 51.9, 55.2, 58.4, 61.6])


def tower(m, name, far):
    cx, foot, deep, rope_y, half = TOWERS[name]
    kind = "short" if name == "middle" else "tall"
    grown = (rope_y - foot) / RISE[kind]
    hs, rs = np.array(SKIN[kind][0]) * grown, SKIN[kind][1]
    top = hs[-1]
    radius = lambda t: np.interp(t, hs, rs)
    turn = lambda t: -150 * max(0, 1 - t / (top - 3.5))         # of the slots, from the crossing of the axes

    def at(t, angle, r):
        a = np.radians(angle)
        return np.array([cx + r * np.cos(a), foot + t, -r * np.sin(a)])

    # The feet
    if name == "south" and not far:
        # Four legs under a ring, with water between them.
        loft(m, "concrete", [round_(24, r, y, cx) for r, y in ((5.42, 4.3), (5.3, 5.8))])
        for k in range(4):
            a = turn(0) + 45 + 90 * k + np.linspace(-29, 29, 5)
            loft(m, "concrete", [[*(at(y - foot, q, r) for q in a), *(at(y - foot, q, 3.1) for q in a[::-1])]
                                 for y, r in ((deep, 5.75), (4.3, 5.42))])
    else:
        r = radius(0) + .3
        loft(m, "concrete", [round_(6 if far else 24, r, y, cx) for y in ((deep, foot) if far else (deep, foot + .35))])
    arms = [(t * grown, *rest) for t, *rest in ARMS[kind]]
    if far:
        rows = [t * grown for t in ([0, 11.7, 26, 40.9, 65.5] if kind == "tall" else [0, 16, 40])]
        loft(m, "steel", [round_(8, radius(t), foot + t - (.01 if t == 0 else 0), cx, turn=22.5) for t in rows])
        for q in (-1, 1):
            pick = [arms[i] for i in ((0, 2, 4, 6) if kind == "tall" else (0, 3, 5))]
            loft(m, "steel", [[(cx + q * u, foot + t, z) for u, z in ((u0, -w), (u1, -w * .75), (u1, w * .75), (u0, w))]
                              for t, u0, u1, w in pick])
        return

    # Four ribbons of curved plate
    steps = np.linspace(0, top, 19 if kind == "tall" else 14)
    for k in range(4):
        rows = []
        for t in steps:
            a, r = turn(t) + 90 * k + 45, radius(t)
            wall = min(.34, .2 * r)
            # Near the top the section stretches along the line, towards the two arms.
            grow = 1 + .2 * np.clip((t - top + 10) / 10, 0, 1)
            row = np.array([*(at(t, a + q, r) for q in (-25, -8.5, 8.5, 25)), *(at(t, a + q, r - wall) for q in (25, 0, -25))])
            row[:, 0] = cx + (row[:, 0] - cx) * grow
            rows.append(row)
        loft(m, "steel:round", rows, False, [3, 6])
        # Sloping bands across the slot beside the ribbon, falling anticlockwise
        slot = lambda t, f: turn(t) + 90 * k + (f - .5) * 42
        for j, t in enumerate(BANDS * (top - 3.5) / 62):
            r = radius(t)
            drop, tall = .3 * r + .45, .17 * r + .42
            n = 3 if r > 2.4 else 2
            rows = []
            for f in np.linspace(0, 1, n):
                h = t + drop * (.5 - f)
                rows.append([at(h + dy, slot(h, f), r * .985 - d) for dy, d in ((tall / 2, 0), (tall / 2, .24), (-tall / 2, .24), (-tall / 2, 0))])
            loft(m, "steel", rows, False)
            if j > 5:
                h = t + drop * .5 + tall * .5
                bar(m, "steel", at(h, slot(h, 0), r * .8), at(h, slot(h, 1), r * .8), .16)
        # A screen with posts closes the slot at the foot.
        for f in (0, .33, .67):
            a, b = [at(0, slot(0, q), radius(0) * .97) for q in (f, f + .335)]
            c, d = [at(4.1, slot(4.1, q), radius(4.1) * .97) for q in (f + .335, f)]
            quad(m, "grey", a, b, c, d); quad(m, "grey", d, c, b, a)
            if f:
                bar(m, "steel", at(0, slot(0, f), radius(0)), at(4.3, slot(4.3, f), radius(4.3)), .16, out=(0, 0, 1))

    # Landings with rails, joined by a ladder
    for t in np.array([4.4, 11.4, 20, 30, 41, 52]) * top / 65.5:
        r = radius(t) * .86
        loft(m, "grey", [round_(8, r, foot + t + d, cx, turn=22.5) for d in (-.16, 0)])
        rail = round_(8, r, foot + t + 1, cx, turn=22.5)
        for a, b in zip(rail, np.roll(rail, -1, 0)):
            bar(m, "grey", a, b, .1)
    box(m, "grey", cx - .25, cx + .25, foot, foot + top, -.08, .08, (0, 1))

    # The slots end below a plate that joins the two arms.
    (t0, *_), (t1, *_) = arms[0], arms[1]
    box(m, "steel", cx - .6, cx + .6, foot + t0, foot + t1 + .6, -.86, .86)
    box(m, "grey", cx - .5, cx + .5, foot + t1 + .6, foot + t1 + 1.5, -.7, .7, (0, 1))
    for q in (-1, 1):
        rows = []
        for t, u0, u1, w in arms:
            d = u1 - u0
            shape = [(u0, -.9 * w), (u0 + .3 * d, -w), (u0 + .62 * d, -.88 * w), (u0 + .88 * d, -.55 * w), (u1, -.18 * w)]
            shape += [(u, -z) for u, z in shape[::-1]]
            rows.append([(cx + q * u, foot + t, z) for u, z in shape])
        loft(m, "steel:round", rows, True, [9])
        if kind == "short" and q == 1:                             # the northern arm ends in two tall blades, as in 46
            for z in (-.5, .5):
                loft(m, "steel", [[(cx + q * u, foot + h * grown, z + w) for u, h, w in ((u0, h0, -.1), (u1, h1, -.1), (u1, h1, .1), (u0, h0, .1))]
                                  for u0, h0, u1, h1 in ((3.1, 62.1, 5.6, 62.1), (3.4, 63.6, 5.95, 64.9))])
        # A dark channel with a ladder runs up the inner side of each arm.
        for (t, u0, *_), (s, v0, *_) in zip(arms[2:4], arms[3:5]):
            a, b = [(cx + q * (u - .02), foot + h, 0) for u, h in ((u0, t), (v0, s))]
            bar(m, "grey", a, b, .62, .1, out=(1, 0, 0))


def head(m, name, far):
    """Two beams on the arms, frames across them, and a walkway and a row of wheels under each rope."""
    cx, foot, _, c, half = TOWERS[name]
    reach = {"south": 8.4, "north": 5.6, "middle": 6.2}[name]
    line = lambda x, dy, z: (cx + x, rope(cx + x) + dy, z)
    bends = np.array([-1, -.4, 0, .4, 1]) * reach
    if far:
        for z in (-1, 1):
            edge = (-half, 0, half)
            loft(m, "grey", [[line(x, dy, z * w) for dy, w in ((-.05, 3.45), (-.9, 3.45), (-1.25, 1.5), (-.7, 1.5))] for x in edge])
        loft(m, "steel", [[line(x, dy, w) for dy, w in ((-1.9, 1.25), (-1.9, -1.25), (-2.8, -1.25), (-2.8, 1.25))] for x in (-reach, 0, reach)])
    else:
        for z in (-1.05, 1.05):
            loft(m, "steel", [[line(x, dy, z + w) for dy, w in ((-1.9, .2), (-1.9, -.2), (-2.85, -.2), (-2.85, .2))] for x in bends])
            # Flanges, so that the beam reads as steel
            for dy in (-1.86, -2.89):
                loft(m, "steel", [[line(x, dy + h, z + w) for h, w in ((.04, .3), (.04, -.3), (-.04, -.3), (-.04, .3))] for x in bends])
        for x in np.linspace(-reach, reach, 5):
            bar(m, "steel", line(x, -2.35, -.86), line(x, -2.35, .86), .5, .6)
        # Diagonals between the beams, seen from below
        for x0, x1 in ((-reach, -reach * .5), (reach * .5, reach)):
            bar(m, "steel", line(x0, -2.5, -.9), line(x1, -2.5, .9), .25)
    frames = {"south": (-9, 0, 9), "north": (-5.4, 0, 5.4), "middle": (-3.4, 3.4)}[name]
    if far:
        frames = (0,) if name == "middle" else frames[::2]
    for x in frames:
        frame(m, cx + x, far)
    if not far:
        walkways(m, cx - half, cx + half)
        wheels(m, cx - half, cx + half)
    if name == "south" and not far:
        x, y, _ = line(9, 2.3, 0)
        bar(m, "steel", (x, y, 1), (x, y + 1.5, 1), .1, out=(0, 0, 1))
        bar(m, "red", (x, y + 1.4, 1), (x + .3, y + 1.1, 2.4), .34)


def frame(m, x, far):
    y = rope(x)
    if far:
        box(m, "steel", x - .25, x + .25, y + 1.8, y + 2.3, -3.6, 3.6)
        for z in (-1.85, 1.85):
            box(m, "steel", x - .25, x + .25, y - 1.1, y + 1.8, z - .25, z + .25, (1,))
        return
    box(m, "steel", x - .16, x + .16, y + 1.95, y + 2.3, -3.6, 3.6)
    box(m, "steel", x - .25, x + .25, y - .1, y + .5, -1.75, 1.75, (2, 4))
    box(m, "steel", x - .18, x + .18, y + 1.2, y + 1.36, -1.7, 1.7, (2, 4))
    for q in (-1, 1):
        box(m, "steel", x - .22, x + .22, y - 1.95, y + 1.95, q * 1.85 - .17, q * 1.85 + .17, (0, 1))
        bar(m, "steel", (x, y + .3, q * 1.95), (x, y + 2, q * 2.85), .28, out=(1, 0, 0))
        # The pin that carries the wheels, and the sheave guard at the tip of the beam
        bar(m, "steel", (x, y - .75, q * 1.9), (x, y - .75, q * 2.95), .34)
        bar(m, "steel", (x + 1.6, y - .5, q * 1.85), (x, y + 1.9, q * 1.85), .12)
        box(m, "grey", x - .3, x + .3, y + 1.8, y + 2.45, q * 3.6 - .12, q * 3.6 + .12)
        box(m, "dark", x - .2, x + .2, y + 2.3, y + 2.7, q * 2.3 - .2, q * 2.3 + .2, (0,))


def walkways(m, x0, x1):
    n = round((x1 - x0) / 1.05)
    edge = np.linspace(x0, x1, n + 1)
    level = lambda x: rope(x) - 1.25
    for q in (-1, 1):
        a, b = sorted((q * 1.45, q * 2.3))
        for u, v in zip(edge, edge[1:]):
            y = level((u + v) / 2)
            box(m, "grey", u + .06, v - .06, y - .1, y, a, b, (3, 5))
        for z in (1.45, 2.3):
            tube(m, "steel", [(x, level(x) - .16, q * z) for x in edge[::3]] + ([(x1, level(x1) - .16, q * z)] if n % 3 else []), .1)
        posts = np.linspace(x0, x1, round((x1 - x0) / 2) + 1)
        for x in posts:
            bar(m, "steel", (x, level(x), q * 1.45), (x, level(x) + 1.1, q * 1.45), .1, out=(1, 0, 0))
        for h in (.6, 1.1):
            tube(m, "steel", [(x, level(x) + h, q * 1.45) for x in posts[::2]] + ([(x1, level(x1) + h, q * 1.45)] if len(posts) % 2 == 0 else []), .06)
        for x, s in ((x0, 1), (x1, -1)):       # the cage at each end
            y = level(x)
            bar(m, "steel", (x, y, q * 2.3), (x, y + 1.1, q * 2.3), .1, out=(1, 0, 0))
            bar(m, "steel", (x, y + 1.1, q * 1.45), (x, y + 1.1, q * 2.3), .1)
            bar(m, "steel", (x + s * .2, y - .1, q * 1.5), (x + s * 3.4, rope(x + s * 3.4) - 2.3, q * 1.05), .14)


def wheels(m, x0, x1):
    n = round((x1 - x0) / .75)
    xs = x0 + (np.arange(n) + .5) * (x1 - x0) / n
    a = np.pi / 2 + np.arange(7) * np.pi * 2 / 7
    for q in (-1, 1):
        for x in xs:
            y = rope(x) - .36
            ring = np.stack([x + .3 * np.cos(a), y + .3 * np.sin(a), np.zeros(7)], 1)
            loft(m, "dark", [ring + [0, 0, q * GAUGE - .09], ring + [0, 0, q * GAUGE + .09]])
            hub = [(x + .19 * c, y + .19 * s, q * (GAUGE + .11)) for c, s in ((1, 0), (.31, .95), (-.81, .59), (-.81, -.59), (.31, -.95))]
            m.add("grey", [[hub[0], hub[i], hub[i + 1]][::q] for i in (1, 2, 3)])
        for i in range(0, n, 6):
            g = xs[i:i + 6]
            u, v = g[0] - .1, g[-1] + .1
            bar(m, "grey", (u, rope(u) - .42, q * 2.98), (v, rope(v) - .42, q * 2.98), .14, .34, caps=True)
            bar(m, "dark", (u + .8, rope(u + .8) - .8, q * 2.8), (v - .8, rope(v - .8) - .8, q * 2.8), .22, .42, caps=True)


# The cabins

# Height above the floor, half the length along the line, half the width across it. Barrel sides, from 08 and 26.
SHELL = [(0, .78, .84), (.32, .95, 1.04), (.8, 1.05, 1.15), (1.28, 1.05, 1.15), (1.64, .98, 1.08), (1.94, .87, .95), (2.15, .75, .82)]


def cabin(m, x, side, far):
    y, z = rope(x) - 4.15, side * (GAUGE - .45)
    if far:
        box(m, "window", x - .95, x + .95, y, y + 2.2, z - 1.05, z + 1.05)
        return
    k = .15
    rows = [[(u, w - k), (u - k, w), (-u + k, w), (-u, w - k), (-u, -w + k), (-u + k, -w), (u - k, -w), (u, -w + k)] for _, u, w in SHELL]
    p = np.array([[(x + u, y + h, z + side * w) for u, w in row] for (h, *_), row in zip(SHELL, rows)])
    flip = slice(None, None, -side)
    paint = ["steel", "red", "window", "window", "window", "dark"]
    for i in range(6):
        for j in range(8):
            a, b, c, d = p[i, j], p[i, (j + 1) % 8], p[i + 1, (j + 1) % 8], p[i + 1, j]
            name = "steel" if j % 2 == 0 else paint[i]
            # The doors are on the outer side. Their frames are part of the skin.
            cuts = [0, .19, .27, .455, .545, .73, .81, 1] if j == 1 and 0 < i < 5 else [0, 1]
            for n, (f, g) in enumerate(zip(cuts, cuts[1:])):
                e = [a + (b - a) * f, a + (b - a) * g, d + (c - d) * g, d + (c - d) * f]
                m.add("dark" if n % 2 else name, [[e[0], e[1], e[2]][flip], [e[0], e[2], e[3]][flip]])
    for row, turn in ((p[0], side), (p[-1], -side)):
        m.add("grey", [[row[0], row[i], row[i + 1]][::turn] for i in range(1, 7)])
    b = lambda *a: box(m, *a)
    for u in (-1, 1):
        for w in (-1, 1):
            b("dark", x + u * 1.0 - .1, x + u * 1.0 + .1, y + .85, y + 1.38, z + w * 1.1 - .1, z + w * 1.1 + .1, (5 if u > 0 else 3, 4 if w > 0 else 2))
    b("dark", x - .74, x + .74, y - .13, y + .09, *sorted((z + side * .75, z + side * 1.12)))
    b("grey", x - .3, x + .3, y + 2.12, y + 2.28, z - .7, z + .7, (0,))
    # The hanger bows outwards from the grip and comes back over the roof.
    path = [(0, 4.15), (.1, 3.85), (.17, 3.35), (.17, 2.95), (.06, 2.65), (-.17, 2.45), (-.45, 2.38), (-.85, 2.38)]
    points = np.array([(x, y + h, side * (GAUGE + w)) for w, h in path])
    t = np.gradient(points, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    u = np.array([1., 0, 0]); v = np.cross(t, u)
    loft(m, "grey", points[:, None] + np.stack([.08 * u + .08 * v, .08 * u - .08 * v, -.08 * u - .08 * v, -.08 * u + .08 * v], 1))
    b("dark", x - .32, x + .32, y + 4.0, y + 4.25, *sorted((side * (GAUGE - .1), side * (GAUGE + .16))))
    b("dark", x - .1, x + .1, y + 4.05, y + 4.27, *sorted((side * (GAUGE + .16), side * (GAUGE + .52))))


def cabins(m, far):
    first, last = -163, 889
    step = (last - first) / 17
    for k in range(17):
        cabin(m, first + step * (k + .25), -1, far)
        cabin(m, first + step * (k + .75), 1, far)


# The stations

HALF = [(0, 10.3), (25, 10.3), (28.5, 9.7), (31.2, 8.2), (33.4, 6.2), (34.9, 3.4), (35.8, 0)]   # way/170081286 and way/170081288


def annex(m, far):
    """The wing and its raised link, way/170081292 and way/731759699. No photo shows them, so they are plain. The survey gives the height."""
    ring = [(-200.4, 31.7), (-178.5, 31.8), (-172.2, 12.9), (-200.4, 12.8)]
    m.hexa("grey", [(x, y, z) for y in (-3, 17.4) for x, z in ring], (0,))
    box(m, "grey", -200.3, -195.1, 9, 17.2, 9, 12.9, (2, 4))
    if far:
        return
    middle = np.mean(ring, 0)
    for (a, b), h0, h1, grow in ((r, *band) for r in zip(ring[:3], ring[1:4]) for band in ((6, 8.2, .05), (10, 12.2, .05), (14, 16.2, .05), (17.2, 17.8, .15))):
        p, q = [np.array(c) + (np.array(c) - middle) * grow / 10 for c in (a, b)]
        loft(m, "window" if h0 < 17 else "steel", [[(c[0], y, c[1]) for c in (p, q, np.array(b), np.array(a))] for y in (h0, h1)])


def pylon(m, name, x, n):
    """The leaning post in front of each station, as in 00 and 06. The southern one is node/2358519536."""
    end = STATIONS[name][0]
    foot, tip = np.array([x, -3 if name == "greenwich" else -6, 0]), np.array([end, rope(end) - 1.9, 0])
    loft(m, "steel", [round_(n, r, p[1], p[0]) for r, p in ((1.45, foot), (.8, tip))])


def station(m, name, far):
    x0, way = (-173.8, -1) if name == "greenwich" else (899.5, 1)
    ground, low, high, start = LEVELS[name]
    half = [(0, 10.3), (25.5, 10.3), (31.6, 8), (35.8, 0)] if far else HALF
    ring = np.array(half + [(a, -b) for a, b in half[-2::-1]])
    place = lambda p, y: np.array([x0 + way * p[0], y, p[1]])

    def inset(d, front=0):
        """The outline drawn in by d. The front only moves by front."""
        c = np.array([18., 0]); s = (ring - c) * [1 - d / 17, 1 - d / 10.3] + c
        s[[0, -1], 0] = start + front
        return s

    upper, lower, base = inset(0, -.4), inset(.5, 0), inset(1.8, 1)
    solid = lambda name, a, ya, b, yb: loft(m, name, [[place(p, ya) for p in a], [place(p, yb) for p in b]])
    foot = -3 if name == "greenwich" else ground
    loft(m, "window" if far else "clear", [[place(p, y) for p in base] for y in (foot, low - .1)], False)
    if not far:                                         # stairs and lifts behind the glass
        solid("grey", inset(5, 5), foot, inset(5, 5), low - .1)
    if name == "docks":
        solid("concrete", inset(1.2, 1.2), ground - 1, inset(1.2, 1.2), ground)
        for a, b in ((10, 7), (30, 5), (10, -7), (30, -5), (15, 7), (21, 7), (15, -7), (21, -7))[:4 if far else 8]:
            c = place((a, b), 0)
            loft(m, "concrete", [round_(4 if far else 8, .7, y, c[0], c[2]) for y in (-6, ground - 1)], False)
    else:
        annex(m, far)
    solid("steel", lower, low - .5, lower, low)
    solid("grey", upper, high - .1, upper, high + .4)
    if far:
        pylon(m, name, x0 + way * 1.4, 4)
        thick = np.array([(a - (.6 if a > 2 else 0), b * .945) for a, b in upper[::-1]])
        shape = np.concatenate([upper, thick])
        import shapely as s
        flat = [np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3] for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(shape)))]
        area = s.Polygon(shape).exterior.is_ccw
        for a, b in zip(shape, np.roll(shape, -1, 0)):
            t = np.array([[place(a, low - .05), place(b, low - .05), place(b, high)], [place(a, low - .05), place(b, high), place(a, high)]])
            m.add("grey", t if area == (way < 0) else t[:, ::-1])
        return

    # The skin alternates clear bays with ribbed, milky ones, and leans out towards the roof.
    walk = lambda r: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(r, axis=0), axis=1))])
    def spread(r, n):
        w = walk(r); f = np.linspace(0, w[-1], n + 1)
        return np.stack([np.interp(f, w, r[:, i]) for i in (0, 1)], 1)
    n = 45
    a, b = spread(lower, n), spread(upper, n)
    y0, y1 = low - .02, high - .1
    for i in range(n):
        p, q, r, t = place(a[i], y0), place(a[i + 1], y0), place(b[i + 1], y1), place(b[i], y1)
        name_ = "clear" if i % 2 else "grey"
        quad(m, name_, p, q, r, t); quad(m, name_, t, r, q, p)
        mid = lambda f, g: (p + (q - p) * f) * (1 - g) + (t + (r - t) * f) * g
        out = np.cross(q - p, t - p); out /= np.linalg.norm(out)
        if np.dot(out, p - place((18, 0), y0)) < 0:
            out = -out
        if i % 2:
            bar(m, "steel", mid(0, .55), mid(1, .55), .16)
        else:
            for f in (.33, .67):
                bar(m, "grey", mid(f, 0), mid(f, 1), .12, .14, out=out)
    for p, q in zip(a, b):
        bar(m, "steel", place(p, y0), place(q, y1), .2, .24, out=(1, 0, .01))
    for p in spread(base, 26):
        bar(m, "dark", place(p, ground), place(p, low - .5), .16, out=(1, 0, .01))
    for a_ in (4, 10, 16, 22, 27):                          # roof trusses and slanting struts behind the glass
        bar(m, "steel", place((a_, -9.6), high - .5), place((a_, 9.6), high - .5), .35, .6)
        for q in (-1, 1):
            bar(m, "steel", place((a_, q * 9), low), place((a_ + 3, q * 9.4), high - .3), .24, out=(1, 0, .01))
    # The machine: housings over both tracks, the red wheel that turns the rope and its concrete leg
    y = INSIDE[name]
    for q in (-1, 1):
        box(m, "steel", *sorted((x0 + way * 9, x0 + way * 23)), y + .35, y + 1.7, q * 3.2 - .75, q * 3.2 + .75)
    c = place((25, 0), 0)
    loft(m, "red", [round_(16, 3.2, y + d, c[0]) for d in (-.12, .16)])
    loft(m, "grey", [round_(12, 4.1, y + d, c[0]) for d in (.4, 1.3)])
    box(m, "concrete", c[0] - 1, c[0] + 1, low, y + .4, -.7, .7, (0,))
    end = STATIONS[name]
    y = rope(end[0])
    pylon(m, name, x0 + way * 1.4, 14)
    for z in (-1.05, 1.05):
        loft(m, "steel", [[(end[0] + x, rope(end[0] + x) + dy, z + w) for dy, w in ((-1.9, .2), (-1.9, -.2), (-2.6, -.2), (-2.6, .2))] for x in (-3.8, 0, 3.8)])
    bar(m, "steel", (end[0], y - 2.2, -1.3), (end[0], y - 2.2, 1.3), .9, .6, caps=True)
    for x in (-5, 0, 5):
        frame(m, end[0] + x, False)
    walkways(m, end[0] - 6, end[0] + 6)
    wheels(m, end[0] - 6, end[0] + 6)


# In the river, by the South Tower

RIVER = 3                                              # the boom floats at this height
DOLPHINS = [(30, 9), (-27, 60), (-4, -70)]
BOOM = [(-4, -66), (17, -38), (28, -10), (28.5, 5)], [(30, 14), (14, 34), (-10, 48), (-24, 57)]


def river(m, far):
    """Clusters of piles and a floating boom keep ships away. Positions come from 20, 49 and 51."""
    for x, z in DOLPHINS:
        corners = [(x + a, z + b) for a, b in ((-2.7, -2.7), (2.7, -2.7), (2.7, 2.7), (-2.7, 2.7))]
        if far:
            box(m, "steel", x - 3.3, x + 3.3, 7.2, 8.6, z - 3.3, z + 3.3)
        for u, w in corners:
            loft(m, "steel", [round_(3 if far else 10, .75 if far else .65, y, u, w) for y in (-6, 7.3 if far else 8.6)])
            if not far:
                loft(m, "steel", [round_(10, .85, y, u, w) for y in (3.2, 3.9)])
        for (a, b), (c, d) in zip(corners, corners[1:] + corners[:1]):
            if far:
                continue
            tube(m, "steel", [(a, 7.7, b), (c, 7.7, d)], .5, 8)
            tube(m, "steel", [(a, 3.5, b), (c, 3.5, d)], .22, 4)
            for h in (.55, 1.1):
                bar(m, "steel", (a, 8.6 + h, b), (c, 8.6 + h, d), .08)
            bar(m, "steel", (a, 8.6, b), (a, 9.7, b), .1, out=(1, 0, 0))
    if far:     # The boom has no solid shape. Under a higher river it would be a wall that nobody sees.
        return
    for line in BOOM:
        line = [np.array([x, RIVER + .15, z]) for x, z in line]
        for a, b in zip(line, line[1:]):
            n = max(1, round(np.linalg.norm(b - a) / 12))
            for i in range(n):
                p, q = a + (b - a) * (i + .02) / n, a + (b - a) * (i + .98) / n
                tube(m, "steel", [p, q], .55, 8, True)
            tube(m, "dark", [a, b], .3, 4)


def build(far):
    m = Model(MATERIALS)
    for name in TOWERS:
        tower(m, name, far)
        head(m, name, far)
    ropes(m, far)
    cabins(m, far)
    for name in STATIONS:
        station(m, name, far)
    river(m, far)
    turn = np.array([[LINE[0], 0, LINE[1]], [0, 1, 0], [-LINE[1], 0, LINE[0]]])
    east, north = SOUTH - POINT
    for name, parts in m.tris.items():
        m.tris[name] = [p @ turn.T + [east, 0, -north] for p in parts]
        if parts:
            print(name, sum(len(p) for p in parts), end="  ")
    path = Path(__file__).with_name("cable-car-far.glb" if far else "cable-car.glb")
    m.save(path)
    if not far:
        smooth(path)


build(False)
build(True)
