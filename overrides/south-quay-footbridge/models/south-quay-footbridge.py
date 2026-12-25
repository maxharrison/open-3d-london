"""South Quay Footbridge over South Dock, Canary Wharf.

Plan positions are metres east of E537500 and north of N180000, and heights are metres above Ordnance Datum.
s runs along OSM way/188596213 from its north end, and the offset d is positive to the east of that line.
The cameras of 14 photos were solved together against the mapped line. That gave the mast, its brackets and the rods.
"""
import json
import struct
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

from kit import Model

# Heights that need the survey. Everything else hangs from these two.
QUAY_SOUTH = 5.0                                       # South Quay Walk at the south end
QUAY_NORTH = 5.0                                       # the promenade at the foot of the north steps
STEP = .16                                             # 12 risers, from way/1094511675
LANDING = QUAY_NORTH + 12 * STEP
BED = -6.5

POINT = np.array([537506, 179982])
MATERIALS = {"steel": (0xB7BCBF, .15, .5), "floor": (0xA3A8AA, 0, .8), "screen": (0x9C9A90, .1, .65), "dark": (0x43474A, 0, .8),
             "stone": (0xCFC5AE, 0, .9), "concrete": (0x8F8D86, 0, .9), "steel:round": (0xB7BCBF, .15, .5)}
FAR = {"steel": (0xB7BCBF, .15, .5), "floor": (0xA3A8AA, 0, .8), "screen": (0x8A8A83, 0, .7), "dark": (0x43474A, 0, .8),
       "stone": (0xCFC5AE, 0, .9), "concrete": (0x77766F, 0, .9), "rail": (0x9BA0A1, 0, .7)}
UP = np.array([0., 1., 0.])

# The mapped centre line
LINE = np.array([(7.8, 24.5), (8.6, 13), (9.2, 2.3), (9.3, -14.8), (7.8, -25.6), (5.7, -35.4), (2.3, -44.4), (-1.6, -52.4), (-6.3, -58.8)])
_s = np.r_[0, np.cumsum(np.hypot(*np.diff(LINE, axis=0).T))]
LENGTH = _s[-1]
SPLINE = CubicSpline(_s, LINE)
NORTH_END = 2.9                                        # the swinging deck stops here, at the landing
HALF = 1.6                                             # half the floor between screen and kerb
RISE = .5                                              # of the deck above the straight line between its ends
TUBE, TUBE_D, TUBE_H = .48, -2.36, -.45                # the big tube on the west: radius, offset, height from the floor
EDGE, EDGE_D, EDGE_H = .27, 2.0, -.2                   # the edge tube on the east
SCREEN = 1.3
RAIL, LEAN = 1.2, .45                                  # height of the east rail and how far its top leans out

# The mast
FOOT = np.array([3.7, -23.6])
TIP = np.array([-8.3, -21.4])
TALL = 32.0                                            # from foot to top
SKIN = ([0, .03, .3, .5, .62, .73, .87, 1], [1.05, 1.02, .99, .95, .91, .85, .68, .47])
BRACKETS = [.782, .664, .547, .429, .313, .199, .088]  # from top to bottom, as parts of the mast
RODS_SOUTH = 78.2 - 3.65 * np.arange(7)                # where they meet the tube, for the brackets above
RODS_NORTH = 5.6 + 6.1 * np.arange(7)

# The pier in the dock, between two centres
PIER = np.array([(3.2, -22.7), (5.0, -22.95)])
PIER_R = 2.9


def at(e, n, h):
    return np.array([e - POINT[0] + 537500, h, POINT[1] - 180000 - n])


def floor(s):
    t = (LENGTH - np.asarray(s, float)) / (LENGTH - NORTH_END)
    return QUAY_SOUTH + .05 + (LANDING - QUAY_SOUTH - .05) * t + 4 * RISE * t * (1 - t)


def plan(s, d):
    """A point beside the line. The line runs straight on past its south end."""
    q = min(s, LENGTH)
    along = SPLINE(q, 1); along /= np.hypot(*along)
    return SPLINE(q) + along * (s - q) + np.array([-along[1], along[0]]) * d


def deck(s, d, h):
    return at(*plan(s, d), floor(min(s, LENGTH)) + h)


# Shapes

def loft(m, names, rows, caps=("steel", "steel")):
    """Join closed sections into a solid that faces outwards. names has one material, or one for each side."""
    rows = np.asarray(rows, float); n = rows.shape[1]
    names = [names] * n if isinstance(names, str) else names
    a, b = rows[:-1], rows[1:]
    c, d = np.roll(a, -1, 1), np.roll(b, -1, 1)
    sides = np.stack([np.stack([a, c, d], 2), np.stack([a, d, b], 2)], 2)     # row, side, half, corner, axis
    ends = [np.array([[r[0], r[i], r[i + 1]] for i in range(1, n - 1)]) for r in (rows[0][::-1], rows[-1])]
    ends[0] = np.array([[rows[0][0], rows[0][i + 1], rows[0][i]] for i in range(1, n - 1)])
    every = np.concatenate([sides.reshape(-1, 3, 3), *ends]) - rows.mean((0, 1))
    turn = np.einsum("ij,ij->", every[:, 0], np.cross(every[:, 1], every[:, 2])) < 0
    flip = lambda t: t[:, ::-1] if turn else t
    for name in dict.fromkeys(names):
        m.add(name, flip(sides[:, [i for i in range(n) if names[i] == name]].reshape(-1, 3, 3)))
    for name, t in zip(caps, ends):
        if name:
            m.add(name, flip(t))


def tube(m, path, r, n, name="steel:round", caps="steel"):
    """A round bar along a path. r is one radius or one for each point."""
    p = np.asarray(path, float); t = np.gradient(p, axis=0)
    ref = UP if abs(t[0, 1]) < .9 * np.linalg.norm(t[0]) else np.array([1., 0, 0])
    side = np.cross(t, ref); side /= np.linalg.norm(side, axis=1)[:, None]
    up = np.cross(side, t); up /= np.linalg.norm(up, axis=1)[:, None]
    a = np.pi / n + np.arange(n) * 2 * np.pi / n
    r = np.broadcast_to(r, len(p))[:, None, None]
    loft(m, name, p[:, None] + r * (np.cos(a)[None, :, None] * side[:, None] + np.sin(a)[None, :, None] * up[:, None]), (caps, caps))


def ring(m, path, r, n, name="steel:round"):
    """A round bar along a level, closed path."""
    p = np.asarray(path, float); t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    out = np.cross(t, UP); out /= np.linalg.norm(out, axis=1)[:, None]
    a = np.arange(n) * 2 * np.pi / n
    rows = p[:, None] + r * (np.cos(a)[None, :, None] * out[:, None] + np.sin(a)[None, :, None] * UP)
    loft(m, name, np.concatenate([rows, rows[:1]]), (None, None))


def slab(m, name, xy, h0, h1, top=None):
    """The kit's prism has no underside, and most of these hang over water."""
    one = Model({"side": None, "top": None})
    one.prism("side", [at(*p, 0)[[0, 2]] * [1, -1] for p in xy], h0, h1, "top")
    roof = np.concatenate(one.tris["top"])
    m.add(name, np.concatenate(one.tris["side"])); m.add(top or name, roof)
    under = roof[:, ::-1].copy(); under[..., 1] = h0
    m.add(name, under)


def wall(m, name, a, b, h0, h1, thick):
    """An upright wall whose inner face runs from a to b. It grows to the right of that line. h0 can be one height or two."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = (b - a) / np.hypot(*(b - a)); out = np.array([u[1], -u[0]]) * thick
    low = np.broadcast_to(h0, 2)
    m.hexa(name, [at(*a, low[0]), at(*(a + out), low[0]), at(*(b + out), low[1]), at(*b, low[1]),
                  at(*a, h1), at(*(a + out), h1), at(*(b + out), h1), at(*b, h1)])


def smooth(path):
    """Give the last mesh part, the round steel, soft normals. The kit writes none, so every other face stays flat."""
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


# The deck

MAST_S = 48.4                                          # the mast stands beside this point of the line


def deck_full(m):
    S = np.linspace(NORTH_END, LENGTH + .5, 41)
    # Floor, kerb strip on the east, then the dark underside that hangs between the two tubes.
    section = [(-1.72, 0), (HALF, 0), (HALF, .07), (1.86, .07), (1.86, -.32), (1.1, -.55), (-1.3, -.8), (-1.95, -.6)]
    loft(m, ["floor", "steel", "steel", "steel", "dark", "dark", "dark", "dark"],
         [[deck(s, d, h) for d, h in section] for s in S], ("dark", "dark"))
    S = np.linspace(NORTH_END, LENGTH - .2, 41)
    tube(m, [deck(s, EDGE_D, EDGE_H) for s in S], EDGE, 10)
    for part in (np.linspace(NORTH_END, MAST_S - 2.4, 22), np.linspace(MAST_S + 2.4, LENGTH - .2, 18)):
        tube(m, [deck(s, TUBE_D, TUBE_H) for s in part], TUBE, 14)
    # Collars on the big tube, two for each rod in the north and one in the south.
    for s in [*np.arange(RODS_NORTH[0] - 1.5, MAST_S - 3, 3.05), MAST_S - 2.45, MAST_S + 2.45, *np.arange(RODS_SOUTH[-1] - 1.8, LENGTH - 1, 3.65)]:
        tube(m, [deck(s + q, TUBE_D, TUBE_H) for q in (-.06, .06)], TUBE + .05, 14, "steel")
    # Ribs under the deck
    for s in np.arange(NORTH_END + 3, LENGTH - 3, 3.05):
        c = [deck(s + q, d, h) for h0 in (0, 1) for q, d, h in ((-.1, -1.9, (-.95, -.5)[h0]), (-.1, 1.75, (-.52, -.3)[h0]), (.1, 1.75, (-.52, -.3)[h0]), (.1, -1.9, (-.95, -.5)[h0]))]
        m.hexa("dark", c)

    # The rail on the east leans out.
    lean = lambda h: 1.78 + LEAN * h / RAIL
    S = np.linspace(NORTH_END + .15, LENGTH - .3, 41)
    for s in S:
        d = lambda h: lean(h)
        m.hexa("steel", [deck(s + q, d(h) + w, h) for h in (.02, RAIL - .03) for q, w in ((-.05, -.09), (.05, -.09), (.05, .07), (-.05, .07))])
    tube(m, [deck(s, lean(RAIL), RAIL) for s in S], .065, 6)
    for h in (.32, .62, .92):
        tube(m, [deck(s, lean(h), h) for s in S], .058, 3, "steel")

    # The screen on the west, with tapered dark studs and long holes on its outer face.
    S = np.linspace(NORTH_END, LENGTH - .3, 41)
    loft(m, "screen", [[deck(s, d, h) for d, h in ((-1.72, -.1), (-HALF, -.1), (-HALF, SCREEN), (-1.72, SCREEN))] for s in S], ("screen", "screen"))
    loft(m, "steel", [[deck(s, d, h) for d, h in ((-1.77, SCREEN - .02), (-1.55, SCREEN - .02), (-1.55, SCREEN + .07), (-1.77, SCREEN + .07))] for s in S])
    for s in np.arange(NORTH_END + .5, LENGTH - .5, .94):
        if abs(s - MAST_S) < .9:
            continue
        m.hexa("dark", [deck(s + q * w, d, h) for h, w in ((-.1, .23), (SCREEN - .03, .1)) for q, d in ((-1, -1.79), (1, -1.79), (1, -1.7), (-1, -1.7))], (0,))
        for h0, h1, w in ((.2, .55, .09), (.67, .98, .07)):
            a, b, c, d = (deck(s + q * w, -1.825, h) for q, h in ((-1, h0), (1, h0), (1, h1), (-1, h1)))
            m.add("screen", [[a, b, c], [a, c, d]])


def deck_far(m):
    S = np.linspace(NORTH_END, LENGTH + .5, 21)
    # One solid: the floor, a closed parapet on each side, the tubes and the underside.
    section = [(-HALF, 0), (HALF, 0), (HALF, 1.1), (2.12, 1.1), (2.12, .03), (2.27, -.2), (2.0, -.45), (-1.3, -.8),
               (-2.36, -.93), (-2.84, -.45), (-2.36, .03), (-2.12, .03), (-2.12, SCREEN), (-HALF, SCREEN)]
    names = ["floor", "rail", "steel", "rail", "steel", "steel", "dark", "dark", "steel", "steel", "steel", "screen", "steel", "screen"]
    rows = np.array([[deck(s, d, h) for d, h in section] for s in S])
    loft(m, names, rows, (None, None))
    # The end faces have hollows, so they are cut into convex pieces.
    pieces = [(1, 2, 3, 4), (7, 0, 1, 4, 5, 6), (0, 7, 8, 9, 10), (0, 10, 11), (0, 11, 12, 13)]
    out = rows[0].mean(0) - rows[1].mean(0)
    for row, way in ((rows[0], out), (rows[-1], rows[-1].mean(0) - rows[-2].mean(0))):
        for piece in pieces:
            for i in range(1, len(piece) - 1):
                t = row[[piece[0], piece[i], piece[i + 1]]]
                m.add("dark", t if np.dot(np.cross(t[1] - t[0], t[2] - t[0]), way) > 0 else t[::-1])


# The mast, its rods and the pier

BASE = float(floor(MAST_S)) - .1                       # the top of the hub, where the mast stands
A, B = at(*FOOT, BASE), at(*TIP, BASE + TALL)
AXIS = (B - A) / np.linalg.norm(B - A)


def skin(t):
    return np.interp(t, *SKIN)


def mast_rows(ts, n):
    """Level sections, so that the foot and the top are flat."""
    a = np.arange(n) * 2 * np.pi / n
    out = AXIS - AXIS[1] * UP; out /= np.linalg.norm(out); side = np.cross(out, UP)
    slant = 1 / AXIS[1]                                # a level cut through a leaning tube is longer along the lean
    return [A + (B - A) * t + skin(t) * (np.cos(a)[:, None] * out * slant + np.sin(a)[:, None] * side) for t in ts]


def obround(r, n):
    """The outline of the pier, grown to radius r. n points on each round end."""
    u = PIER[1] - PIER[0]; a0 = np.arctan2(u[1], u[0])
    pts = []
    for c, start in ((PIER[1], a0 - np.pi / 2), (PIER[0], a0 + np.pi / 2)):
        for a in start + np.linspace(0, np.pi, n):
            pts.append(c + r * np.array([np.cos(a), np.sin(a)]))
    return pts


def mast_full(m):
    ts = [0, .03, .15, .3, .4, .5, .56, .62, .68, .73, .8, .87, .94, 1]
    loft(m, "steel:round", mast_rows(ts, 20), (None, "steel"))
    # The top has a flat hood that points the way the mast leans, and a wind vane.
    out = AXIS - AXIS[1] * UP; out /= np.linalg.norm(out); side = np.cross(out, UP); r = skin(1)
    rim = lambda f, h: [B + UP * h + out * x * f + side * z * f for x, z in ((r * 1.05, -r), (r * 1.7, -r * .62), (r * 2.9, 0), (r * 1.7, r * .62), (r * 1.05, r), (-r * .3, r), (-r * .3, -r))]
    loft(m, "dark", [rim(.8, -.12), rim(1, .02)], ("dark", None))
    loft(m, "steel", [rim(1, .02), rim(1, .08)], (None, "steel"))
    tube(m, [B + UP * .05, B + UP * .75], .05, 3, "dark", "dark")
    tube(m, [B + UP * .7 - side * .4, B + UP * .7 + side * .4], .05, 3, "dark", "dark")

    for way, stops in ((-1, RODS_SOUTH), (1, RODS_NORTH)):
        for t, s in zip(BRACKETS, stops):
            low = deck(s, TUBE_D + .1, TUBE_H + TUBE * .8)
            face = np.array([0, 0, -way]) * 1.                      # brackets look along the bridge, north or south
            core = A + (B - A) * t
            tip = core + face * (skin(t) + .55) + np.array([.15, 0, 0])
            u = (low - tip) / np.linalg.norm(low - tip)
            # Two side plates like wedges, and the square plate between them that holds the rod.
            across = np.cross(u, UP); across /= np.linalg.norm(across); tall = np.cross(across, u)
            for q in (-1, 1):
                p = tip + across * q * .22
                back = p + (core - tip) * .75
                m.hexa("steel", [p - tall * .2 - across * .05, p - tall * .2 + across * .05, back - tall * .1 + across * .05, back - tall * .1 - across * .05,
                                 p + tall * .2 - across * .05, p + tall * .2 + across * .05, back + UP * 1.3 + across * .05, back + UP * 1.3 - across * .05])
            m.beam("steel", tip - u * .06, tip + u * .06, .5, .42, tall)
            tube(m, [tip, tip + u * 1.1], .095, 6, "steel:round")
            tube(m, [tip + u * 1.0, low - u * 1.6], .055, 6, "steel:round", None)
            tube(m, [low - u * 1.75, low - u * 1.5, low - u * .5, low + u * .1], [.07, .13, .13, .1], 6, "steel:round")
            # A floodlight beside each rod, aimed up at the mast
            lamp = deck(s + way * .5, -1.98, .28)
            aim = (A + (B - A) * .5) - lamp; aim /= np.linalg.norm(aim)
            tube(m, [lamp - aim * .2, lamp + aim * .2], [.13, .19], 8, "dark", "dark")
            tube(m, [lamp + aim * .2, lamp + aim * .25], .19, 8, "steel")
            m.beam("dark", lamp - UP * .45, lamp - UP * .1, .1, .1, [1, 0, 0])


DRUM = BASE - 1.45                                     # the top of the pier


def hub(m, n, name="steel"):
    """The tapered collar under the mast and the beam that carries the deck."""
    a = np.arange(n) * 2 * np.pi / n
    c = FOOT + [.35, 0]
    loft(m, name, [[at(c[0] + r * np.cos(q), c[1] + r * np.sin(q), h) for q in a] for r, h in ((1.3, BASE - 1.2), (1.62, BASE))])


def pier_full(m):
    hub(m, 18)
    # The hub runs on under the floor, with a platform between the two halves of the big tube.
    slab(m, "steel", [plan(MAST_S - 2.4, -2.9), plan(MAST_S + 2.4, -2.9), plan(MAST_S + 2.4, -1.74), plan(MAST_S - 2.4, -1.74)], BASE - .85, BASE - .02)
    slab(m, "dark", [plan(MAST_S - 1.6, -2.2), plan(MAST_S + 1.6, -2.2), plan(MAST_S + 1.6, 1.3), plan(MAST_S - 1.6, 1.3)], BASE - 1.2, BASE - .35)
    c = PIER.mean(0) + [.4, 0]
    a = np.arange(16) * np.pi / 8
    slab(m, "dark", [c + 2 * np.array([np.cos(q), np.sin(q)]) for q in a], DRUM - .1, BASE - 1.1)
    # Plate on top, louvres, then concrete down into the dock
    layers = [(PIER_R - .12, BED), (PIER_R - .12, DRUM - 1.45)]
    loft(m, "concrete", [[at(*p, h) for p in obround(r, 10)] for r, h in layers], ("concrete", None))
    rows = []
    for i in range(8):
        h = DRUM - 1.45 + i * .17
        rows += [(PIER_R, h), (PIER_R, h + .1), (PIER_R - .07, h + .1), (PIER_R - .07, h + .17)]
    loft(m, "dark", [[at(*p, h) for p in obround(r, 10)] for r, h in rows], ("dark", None))
    slab(m, "concrete", obround(PIER_R + .45, 10), DRUM - .09, DRUM)
    for h in (DRUM - 1.75, DRUM - 2.45):
        ring(m, [at(*p, h) for p in obround(PIER_R + .4, 9)], .15, 6, "dark")
        for p, q in list(zip(obround(PIER_R - .2, 5), obround(PIER_R + .4, 5))):
            m.beam("dark", at(*p, h), at(*q, h), .12, .12, UP)
    # Two ladders on the south side, one down to the water and one up to the hub
    p, u = PIER.mean(0) + [1.2, -PIER_R - .62], np.array([.99, -.13])
    for e, y, lo, hi in ((0, 0, DRUM - 3.2, DRUM + .1), (.1, .75, DRUM, BASE)):
        for q in (-.24, .24):
            c = p + u * (q + e) + [0, y]
            m.beam("steel", at(*c, lo), at(*c, hi), .1, .1, [0, 0, 1])
        for h in np.arange(lo + .2, hi - .05, .34):
            m.beam("steel", at(*(p + u * (e - .2) + [0, y]), h), at(*(p + u * (e + .2) + [0, y]), h), .1, .1, [0, 0, 1])


# The north end: landing, public steps down to the east, and the small steps to the water

TOP = np.array([9.8, 24.2])                            # head and foot of the public steps, way/1094511675
RUN = np.array([15.4, 23.4]) - TOP
GOING = np.hypot(*RUN)
E1 = RUN / GOING; N1 = np.array([-E1[1], E1[0]])
SIDE = 1.3                                             # half the width of the steps
LIFT = np.array([(4.1, 23.0), (4.65, 26.25)])          # the east wall of the lift building, way/1094511673
QUAY = np.array([7.1, 19.85]); E2 = np.array([.988, -.153]); S2 = np.array([-.153, -.988])      # the edge of the dock


def ends(m, far):
    thick = .5 if far else .35
    west, east = plan(NORTH_END, -HALF), plan(NORTH_END, HALF)
    south, north = TOP - N1 * SIDE, TOP + N1 * SIDE
    foot = QUAY_NORTH - 2
    slab(m, "stone", [LIFT[0] - [.08, 0], west - [.6, 0], west, east, east + [.4, 0], south, north, LIFT[1] - [.08, 0]], foot, LANDING, "floor")
    # A strip under the joint, so that no slit shows between the deck and the landing
    slab(m, "stone", [plan(s, d) for s, d in ((NORTH_END - .4, -1.5), (NORTH_END - .4, 1.5), (NORTH_END + .3, 1.5), (NORTH_END + .3, -1.5))], LANDING - .7, LANDING - .03)
    if not far:
        slab(m, "steel", [plan(s, d) for s, d in ((NORTH_END - .15, -1.55), (NORTH_END - .15, 1.55), (NORTH_END + .15, 1.55), (NORTH_END + .15, -1.55))], LANDING - .05, LANDING + .015)
    if far:                                            # a ramp through the middle of the steps, running on into the ground
        run = E1 * (GOING + .5); drop = LANDING - 12 * STEP * (GOING + .5) / GOING
        m.hexa("stone", [at(*south, foot), at(*(south + run), foot), at(*(north + run), foot), at(*north, foot),
                         at(*south, LANDING), at(*(south + run), drop), at(*(north + run), drop), at(*north, LANDING)])
    else:
        for i in range(11):
            p, q = E1 * GOING * i / 11, E1 * GOING * (i + 1) / 11
            slab(m, "stone", [south + p, south + q, north + q, north + p], foot, LANDING - STEP * (i + 1))
    high = LANDING + 1.1
    wall(m, "stone", LIFT[0] - [.08, 0], west, foot, high, thick)
    wall(m, "stone", east, south, foot, high, thick)
    wall(m, "stone", south, south + E1 * GOING, foot, high, thick)
    wall(m, "stone", north + E1 * GOING, north, foot, high, thick)
    wall(m, "stone", north, LIFT[1] - [.08, 0], foot, high, thick)
    # The abutment under the end of the deck
    under = float(floor(NORTH_END)) - .82
    slab(m, "stone", [QUAY - E2 * 2.2 + S2 * .45, QUAY + E2 * 2 + S2 * .45, plan(NORTH_END, 1.7), plan(NORTH_END, -2.6)], BED, under)
    # Low landing for boats and its two flights of steps, private. They stand in front of the quay, see the report.
    low = QUAY_NORTH - 12 * STEP
    box = lambda a, b, h0, h1, name="stone": slab(m, name, [QUAY + E2 * x + S2 * y for x, y in ((a, -.4), (b, -.4), (b, 1.3), (a, 1.3))], h0, h1)
    box(-3.1, 3.1, BED, low, "concrete")
    for way in (-1, 1):
        if far:
            c = [(3.1, BED), (6.2, BED), (6.2, QUAY_NORTH), (5.9, QUAY_NORTH), (3.1, low)]
            loft(m, "stone", [[at(*(QUAY + E2 * way * x + S2 * y), h) for x, h in c] for y in (-.4, 1.3)], ("stone", "stone"))
            continue
        for i in range(12):
            a, b = 3.1 + 3.1 * i / 12, 3.1 + 3.1 * (i + 1) / 12
            box(*sorted((way * a, way * b)), BED, low + STEP * (i + 1))
        p = lambda x, h: at(*(QUAY + E2 * way * x + S2 * 1.2), h)
        m.beam("dark", p(3.2, low + 1.05), p(6.1, QUAY_NORTH + 1), .1, .1, UP)
        for x in (3.2, 4.65, 6.1):
            m.beam("dark", p(x, low + (x - 3.1) / 3.1 * 12 * STEP - .1), p(x, low + (x - 3.1) / 3.1 * 12 * STEP + 1), .1, .1, [0, 0, 1])


def far_model(m):
    deck_far(m)
    loft(m, "steel", mast_rows([0, .5, .73, 1], 8))
    hub(m, 8)
    slab(m, "dark", [plan(MAST_S - 1.6, -2.2), plan(MAST_S + 1.6, -2.2), plan(MAST_S + 1.6, 1.3), plan(MAST_S - 1.6, 1.3)], DRUM - .1, BASE - .5)
    slab(m, "dark", obround(PIER_R + .1, 5), DRUM - 1.45, DRUM)
    slab(m, "concrete", obround(PIER_R + .1, 5), BED, DRUM - 1.45)
    ends(m, True)


if __name__ == "__main__":
    here = Path(__file__).with_suffix("")
    m = Model(MATERIALS)
    deck_full(m); mast_full(m); pier_full(m); ends(m, False)
    m.save(f"{here}.glb"); smooth(here.with_suffix(".glb"))
    m = Model(FAR)
    far_model(m)
    m.save(f"{here}-far.glb")
