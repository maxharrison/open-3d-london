"""The footbridge over Aspen Way at Poplar DLR station: a glazed tube hung from two masts.

s runs along the bridge from its south end, in metres. d is the offset from its middle, positive to the east.
Heights are metres above Ordnance Datum, and h is a height above the foot of the glass.
The plan comes from OSM way/170221171. The cameras of photos 03, 07, 12 and 24 were solved together against it, which gave
the masts, the stays, the pitch of the ribs and all heights above the ground.
"""
import json
import struct
from pathlib import Path

import numpy as np
import shapely as s_

from kit import Model

# From the 1 m LiDAR survey. Everything else hangs from these heights.
DECK = 13.82                                           # the foot of the glass in the middle of the bridge
GROUND_ROAD = 4.55                                     # beside Aspen Way, at the foot of the masts
GROUND_SOUTH = 4.72                                    # the footpath at the foot of the south steps
GROUND_NORTH = 2.45                                    # the paving at the foot of the north steps
DEPTH = -6.2                                           # how far the masts go down, as every bridge has to

POINT = np.array([537650, 180616])
ALONG = np.array([10.5, 77.5]) / np.hypot(10.5, 77.5)
EAST = np.array([ALONG[1], -ALONG[0]])
ASIDE = 1.75                                           # the survey has the tube this much east of the mapped outline
SOUTH = np.array([537642.05, 180573.65]) + EAST * ASIDE   # the middle of the south edge
UP = np.array([0., 1., 0.])

STEEL, VAULT, PANE, DARK, PAVING = 0xADB3B7, 0x839B91, 0x9DB5AA, 0x747A7F, 0x8A8780
MATERIALS = {"steel": (STEEL, .1, .5), "dark": (DARK, 0, .8), "paving": (PAVING, 0, .9), "round": (0xA3A9AE, .1, .5),
             "white": (0xE9ECEB, 0, .7), "vault": (VAULT, 0, .35), "yellow": (0xC4B697, 0, .6), "clear": (PANE, 0, .1)}
FAR = {"steel": (STEEL, .1, .5), "dark": (DARK, 0, .8), "paving": (PAVING, 0, .9), "white": (0xE9ECEB, 0, .7),
       "vault": (0x94A39B, 0, .4), "pane": (0x838C8A, 0, .5)}
SMOOTH = {"round", "white", "vault", "yellow"}         # these get soft normals where a part is round

# The tube
PITCH = 1.135                                          # between ribs
rib = lambda i: 1.6 + PITCH * i
FIRST, LAST = -2, 72                                   # the end hoops
S0, S1 = rib(FIRST) - .2, rib(LAST) + .4               # the ends of the deck
STATION, LIFT = (40, 46), (66, 68)                     # ribs beside the openings to the station and to the north lift
SOUTH_EXIT, NORTH_EXIT = (FIRST, 0), (70, LAST)        # openings on the west, to the steps
R, MID = 2.5, 1.35                                     # radius of the vault and the height of its centre
FOOT, BAR, CUT = 2.4, 2.35, 3.0                        # half width at the foot, height of the yellow bar, top of the openings
FLOOR, HALF = -.25, 1.95                               # the paving below the foot of the glass, and half its width

# The masts and stays
MAST, MAST_D, MAST_R = 35.4, 3.26, .43
PLATE, TOP = DECK + 24.19, DECK + 29.19
UPPER, LOWER = (DECK + 12.49, DECK + 11.19), (DECK - 1.21, DECK - 2.51)     # cross pieces
STAYS = (11.5, 22.8, 33.6)                             # distance of the deck anchors from the masts, both ways
ANCHOR_D, ANCHOR_H = 2.85, -.4


def foot(s):
    """The height of the foot of the glass. The deck is highest in the middle."""
    t = (np.asarray(s, float) - 40) / 40
    return DECK - .14 * t - .38 * t * t


def level(s, d, y):
    e, n = SOUTH + ALONG * s + EAST * d - POINT
    return np.array([e, y, -n])


def at(s, d, h):
    return level(s, d, foot(s) + h)


# Shapes

class Parts(Model):
    """A kit model that keeps soft normals for round parts."""
    def __init__(self, materials):
        super().__init__(materials)
        self.normals = {name: [] for name in materials}

    def add(self, name, tris, normals=None):
        t = np.asarray(tris, float).reshape(-1, 3, 3)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); size = np.linalg.norm(n, axis=1)
        keep = size > 1e-6
        flat = np.repeat((n[keep] / size[keep, None])[:, None], 3, 1)
        self.tris[name].append(t[keep])
        self.normals[name].append(flat if normals is None else np.asarray(normals, float).reshape(-1, 3, 3)[keep])

    def save(self, path, smooth=()):
        blob, views, accessors, prims, mats, count = b"", [], [], [], [], 0
        def store(data, kind, target, **extra):
            nonlocal blob
            views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": data.nbytes, "target": target})
            blob += data.tobytes() + b"\0" * (-data.nbytes % 4)
            accessors.append({"bufferView": len(views) - 1, "count": len(data), **kind, **extra})
            return len(accessors) - 1
        vector = {"componentType": 5126, "type": "VEC3"}
        for name, parts in self.tris.items():
            if not parts:
                continue
            p = np.concatenate(parts).reshape(-1, 3).astype("<f4").round(3); count += len(p) // 3
            if name in smooth:
                p = np.hstack([p, np.concatenate(self.normals[name]).reshape(-1, 3).astype("<f4").round(2)])
            unique, index = np.unique(p + 0., axis=0, return_inverse=True)
            corners = unique[:, :3].copy()
            use = {"POSITION": store(corners, vector, 34962, min=corners.min(0).tolist(), max=corners.max(0).tolist())}
            if name in smooth:
                n = unique[:, 3:].copy()
                use["NORMAL"] = store((n / np.linalg.norm(n, axis=1)[:, None]).astype("<f4"), vector, 34962)
            index = index.reshape(-1).astype("<u2" if len(unique) < 65536 else "<u4")
            prims.append({"attributes": use, "indices": store(index, {"componentType": 5123 if index.itemsize == 2 else 5125, "type": "SCALAR"}, 34963),
                          "material": len(mats)})
            colour, metal, rough = self.materials[name]
            rgb = [((colour >> n & 255) / 255) ** 2.2 for n in (16, 8, 0)]
            mats.append({"name": name, "pbrMetallicRoughness": {"baseColorFactor": [*rgb, 1], "metallicFactor": metal, "roughnessFactor": rough}})
        doc = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}], "meshes": [{"primitives": prims}],
               "materials": mats, "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}
        text = json.dumps(doc, separators=(",", ":")).encode(); text += b" " * (-len(text) % 4)
        data = struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A) + text
        Path(path).write_bytes(data + struct.pack("<II", len(blob), 0x004E4942) + blob)
        print(f"{path}: {count} triangles, {28 + len(text) + len(blob)} bytes")


def sweep(m, names, shape, rows, caps=True):
    """Move a flat shape through rows, functions from (u, v) to a position, and close it into a solid that faces outwards.
    names is one material, or one for each edge of the shape. caps is a material, True for the first name, or False."""
    shape = [tuple(p) for p in shape]; n = len(shape)
    names = [names] * n if isinstance(names, str) else names
    if s_.Polygon(shape).exterior.is_ccw is False:
        shape = shape[::-1]; names = names[-2::-1] + names[-1:]
    p = np.array([[row(*q) for q in shape] for row in rows])
    a, b = p[:-1], p[1:]; c, e = np.roll(a, -1, 1), np.roll(b, -1, 1)
    sides = np.stack([np.stack([a, c, e], 2), np.stack([a, e, b], 2)], 2)
    flat = np.array([np.asarray(s_.geometry.polygon.orient(t).exterior.coords)[:3] for t in s_.get_parts(s_.constrained_delaunay_triangles(s_.Polygon(shape)))])
    ends = [np.array([[row(*q) for q in t] for t in flat]) for row in (rows[0], rows[-1])]
    ends[0] = ends[0][:, ::-1]
    every = np.concatenate([sides.reshape(-1, 3, 3), *ends]) - p.mean((0, 1))
    turn = np.einsum("ij,ij->", every[:, 0], np.cross(every[:, 1], every[:, 2])) < 0
    flip = lambda t: t[:, ::-1] if turn else t
    for name in dict.fromkeys(names):
        if name:
            m.add(name, flip(sides[:, [i for i in range(n) if names[i] == name]].reshape(-1, 3, 3)))
    if caps:
        for t in ends:
            m.add(names[0] if caps is True else caps, flip(t))


def tube(m, path, r, n, name="round", caps=True):
    """A round bar along a path, with soft normals. r is one radius or one for each point."""
    p = np.asarray(path, float); t = np.gradient(p, axis=0)
    ref = UP if abs(t[0, 1]) < .9 * np.linalg.norm(t[0]) else np.array([1., 0, 0])
    side = np.cross(t, ref); side /= np.linalg.norm(side, axis=1)[:, None]
    up = np.cross(side, t); up /= np.linalg.norm(up, axis=1)[:, None]
    a = np.arange(n + 1) * 2 * np.pi / n
    out = np.cos(a)[None, :, None] * side[:, None] + np.sin(a)[None, :, None] * up[:, None]
    q = p[:, None] + np.broadcast_to(r, len(p))[:, None, None] * out
    quads = lambda v: np.stack([np.stack([v[:-1, :-1], v[1:, :-1], v[1:, 1:]], 2), np.stack([v[:-1, :-1], v[1:, 1:], v[:-1, 1:]], 2)], 2).reshape(-1, 3, 3)
    tris = quads(q)
    good = np.einsum("ij,ij->", np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), quads(out)[:, 0]) > 0
    m.add(name, tris if good else tris[:, ::-1], quads(out) if good else quads(out)[:, ::-1])
    if caps:
        for ring, way in ((q[0], -t[0]), (q[-1], t[-1])):
            fan = np.array([[ring[0], ring[i], ring[i + 1]] for i in range(1, n - 1)])
            m.add(name, fan if np.dot(np.cross(fan[0][1] - fan[0][0], fan[0][2] - fan[0][0]), way) > 0 else fan[:, ::-1])


def box(m, name, s, d, y, place=level):
    """A block between two values each of s, d and height."""
    sweep(m, name, [(s[0], d[0]), (s[1], d[0]), (s[1], d[1]), (s[0], d[1])], [lambda a, b, h=h: place(a, b, h) for h in y])


def strip(m, name, a, b, want, na=None, nb=None):
    """A band between two lines of points, facing the way of want. na and nb are soft normals."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    quads = lambda a, b: np.stack([np.stack([a[:-1], b[:-1], b[1:]], 1), np.stack([a[:-1], b[1:], a[1:]], 1)], 1).reshape(-1, 3, 3)
    t, n = quads(a, b), None if na is None else quads(np.asarray(na, float), np.asarray(nb, float))
    if np.einsum("ij,ij->", np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), np.broadcast_to(want, (len(t), 3))) < 0:
        t, n = t[:, ::-1], None if n is None else n[:, ::-1]
    m.add(name, t, n)


def spans(a, b, most=10):
    return np.linspace(a, b, max(2, int(np.ceil((b - a) / most - .01)) + 1))


# The tube, seen in section. A point of the vault is given by its place along the curve, from the west foot (0) to the east foot (14).
_t = [np.arcsin((BAR - MID) / R), np.arcsin((CUT - MID) / R)]
_t += [_t[1] + (np.pi / 2 - _t[1]) * k / 3 for k in (1, 2, 3)]
_side = [(FOOT, 0.), (R, MID), (R * np.cos(_t[0] / 2), MID + R * np.sin(_t[0] / 2))] + [(R * np.cos(a), MID + R * np.sin(a)) for a in _t]
CURVE = np.array([(-d, h) for d, h in _side] + [(d, h) for d, h in _side[-2::-1]])
OUT = np.array([(d, h - MID) if h > MID else (np.sign(d) * R, 0) for d, h in CURVE]); OUT /= np.linalg.norm(OUT, axis=1)[:, None]
W_SPLIT, W_BAR, W_CUT, E_CUT, E_BAR, E_SPLIT, E_END = 2, 3, 4, 10, 11, 12, 14


def reach(i):
    """Which part of the curve is glazed in the bay after rib i, as (from, to)."""
    west = any(a <= i < b for a, b in (LIFT, SOUTH_EXIT, NORTH_EXIT))
    east = STATION[0] <= i < STATION[1] or SOUTH_EXIT[0] <= i < SOUTH_EXIT[1]
    return W_CUT if west else 0, E_CUT if east else E_END


def bays():
    """Runs of bays with the same openings: (first rib, last rib, from, to)."""
    runs = []
    for i in range(FIRST, LAST):
        if runs and runs[-1][2:] == reach(i) and i - runs[-1][0] < 9:
            runs[-1] = (runs[-1][0], i + 1, *runs[-1][2:])
        else:
            runs.append((i, i + 1, *reach(i)))
    return runs


def bent(k, grow):
    return CURVE[k] + OUT[k] * grow


def vault(m):
    normal = lambda k: level(0, OUT[k, 0], OUT[k, 1]) - level(0, 0, 0)
    for i, j, lo, hi in bays():
        a, b = rib(i), rib(j)
        for k in range(lo, hi):
            clear = k < W_SPLIT or k >= E_SPLIT
            line = lambda q, grow: [at(a, *bent(q, grow)), at(b, *bent(q, grow))]
            n0, n1 = normal(k), normal(k + 1); want = n0 + n1
            if clear:
                strip(m, "clear", line(k, 0), line(k + 1, 0), want); strip(m, "clear", line(k, -.02), line(k + 1, -.02), -want)
            else:
                strip(m, "vault", line(k, 0), line(k + 1, 0), want, [n0] * 2, [n1] * 2)
                shade = "vault" if k == 8 else "white"         # one row of panes beside the crown is darker
                strip(m, shade, line(k, -.02), line(k + 1, -.02), -want, [-n0] * 2, [-n1] * 2)
        # Bars along the glass
        for k in (W_BAR, E_BAR):
            if lo < k < hi:
                d, h = bent(k, -.07)
                sweep(m, "yellow", [(d - .05, h - .05), (d + .05, h - .05), (d + .05, h + .05), (d - .05, h + .05)], [lambda u, v, s=s: at(s, u, v) for s in (a, b)])
        for k, open_ in ((W_CUT, lo == W_CUT), (E_CUT, hi == E_CUT)):
            if open_:                                  # an edge beam over each opening
                d, h = bent(k, -.05)
                sweep(m, "steel", [(d - .13, h - .12), (d + .13, h - .12), (d + .13, h + .1), (d - .13, h + .1)], [lambda u, v, s=s: at(s, u, v) for s in (a, b)])


DEEP, SLIM = .3, .12                                   # depth of the ribs inside the glass, west and east
HOLES = np.linspace(np.pi, np.radians(57.5), 10)       # the part of each rib with oval holes runs up from the west and past the crown


def hoop(m, i):
    s = rib(i)
    near = [reach(q) for q in (i - 1, i) if FIRST <= q < LAST]
    lo, hi = min(q[0] for q in near), max(q[1] for q in near)
    w = .05
    # The cap outside the glass
    ks = range(lo, hi + 1)
    low = lambda q: [at(s + q, *bent(k, -.005)) for k in ks]
    top = lambda q: [at(s + q, *bent(k, .06)) for k in ks]
    n = [level(0, *OUT[k]) - level(0, 0, 0) for k in ks]
    north = level(1, 0, 0) - level(0, 0, 0)
    mid = np.array([(n[q] + n[q + 1]) for q in range(len(n) - 1)]).repeat(2, 0)
    strip(m, "steel", top(-w), top(w), mid)
    strip(m, "steel", low(w), top(w), north); strip(m, "steel", low(-w), top(-w), -north)
    # The web inside, a thin plate that shows from both sides, and its inner flange
    ring = lambda a, r: (r * np.cos(a), MID + r * np.sin(a))
    cut = np.pi - np.arcsin((CUT - MID) / R)
    angles = [a for a in HOLES if lo == 0 or a < cut + .01]
    inner = [ring(a, R - DEEP) for a in angles]
    def both(tris):
        t = np.array([[at(s, *q) for q in c] for c in tris])
        m.add("dark", t); m.add("dark", t[:, ::-1])
    cells = []
    for a, b in zip(angles, angles[1:]):
        o = [ring(a, R - .03), ring(b, R - .03), ring(b, R - DEEP), ring(a, R - DEEP)]
        f = lambda x, y: ring(a + (b - a) * x, R - .03 - (DEEP - .03) * y)
        q = [f(.25, .22), f(.75, .22), f(.88, .5), f(.75, .78), f(.25, .78), f(.12, .5)]
        cells += [(o[0], o[1], q[1]), (o[0], q[1], q[0]), (o[1], o[2], q[3]), (o[1], q[3], q[2]), (o[1], q[2], q[1]),
                  (o[2], o[3], q[4]), (o[2], q[4], q[3]), (o[3], o[0], q[0]), (o[3], q[0], q[5]), (o[3], q[5], q[4])]
    both(cells)
    if lo == 0:
        legs = [bent(k, 0) for k in (0, 1)]; back = [(d + DEEP, h) for d, h in legs]
        both([(legs[0], legs[1], back[1]), (legs[0], back[1], back[0])])
        inner = back[:1] + inner
    slim = [np.array(ring(HOLES[-1], R - DEEP))] + [bent(k, -SLIM) for k in range(9, hi + 1)]
    edge = [np.array(ring(HOLES[-1], R - .03))] + [bent(k, -.03) for k in range(9, hi + 1)]
    both([t for q in range(len(slim) - 1) for t in ((edge[q], edge[q + 1], slim[q + 1]), (edge[q], slim[q + 1], slim[q]))])
    inner = np.array([*inner, *slim[1:]])
    mid = (inner[1:] + inner[:-1]) / 2
    want = np.array([level(0, -d, MID - h) - level(0, 0, 0) for d, h in mid]).repeat(2, 0)
    strip(m, "dark", [at(s - w, *q) for q in inner], [at(s + w, *q) for q in inner], want)


BELLY = [(2.52, -.3), (2.2, -.47), (1.5, -.71), (.6, -.85), (-.6, -.85), (-1.5, -.71), (-2.2, -.47), (-2.52, -.3)]


def gaps(west):
    """Where the kerb runs, as pairs of s."""
    holes = [(rib(a), rib(b)) for a, b in ((LIFT, NORTH_EXIT) if west else (STATION,))]
    if west:
        holes.insert(0, (S0, rib(0)))
    runs, s = [], S0
    for a, b in holes:
        if a > s:
            runs.append((s, a))
        s = b
    return runs + ([(s, S1)] if s < S1 - .5 else [])


def deck(m):
    rows = [lambda d, h, s=s: at(s, d, h) for s in spans(S0, S1)]
    body = [(2.52, FLOOR - .01), *BELLY, (-2.52, FLOOR - .01)]
    sweep(m, ["steel"] * (len(body) - 1) + ["dark"], body, rows)      # the paving lies just above
    lines = np.arange(S0, S1 + .3, .6); lines[-1] = S1
    joint = .025
    for i, (a, b) in enumerate(zip(lines, lines[1:])):
        flat = lambda name, s, d: strip(m, name, [at(s[0], d[0], FLOOR), at(s[1], d[0], FLOOR)], [at(s[0], d[1], FLOOR), at(s[1], d[1], FLOOR)], UP)
        flat("dark", (a, a + joint), (-HALF, HALF))
        cuts = [-HALF, *((-1.3, 0, 1.3) if i % 2 else (-.65, .65)), HALF]
        for c, e in zip(cuts, cuts[1:]):
            flat("paving", (a + joint, b), (c + (joint if c > -HALF else 0), e))
    for side in (-1, 1):
        S = spans(S0, S1)
        strip(m, "paving", [at(s, side * HALF, FLOOR) for s in S], [at(s, side * 2.52, FLOOR) for s in S], UP)
        for a, b in gaps(side < 0):
            # Kerb, a dark grating behind it, and the pale edge that the glass stands on
            kerb = [(HALF, FLOOR - .02), (2.52, FLOOR - .02), (2.52, .03), (2.3, .03), (2.3, 0), (2.03, 0), (HALF + .03, 0)]
            names = [None, "steel", "steel", "dark", "dark", "paving", "paving"]
            sweep(m, names, [(side * d, h) for d, h in kerb], [lambda d, h, s=s: at(s, d, h) for s in spans(a, b)], "paving")


def rails(m):
    """The two yellow tubes along the vault, and the trunk with the lights under the crown."""
    S = spans(rib(FIRST), rib(LAST))
    for d in (-1.19, 1.19):
        tube(m, [at(s, d, 2.95) for s in S], .085, 7, "yellow")
    sweep(m, "steel", [(-.13, 3.24), (.13, 3.24), (.13, 3.5), (-.13, 3.5)], [lambda d, h, s=s: at(s, d, h) for s in S])
    for i in range(0, LAST, 3):
        a, b = rib(i) + .2, rib(i) + 1.3
        strip(m, "white", [at(a, -.1, 3.232), at(b, -.1, 3.232)], [at(a, .1, 3.232), at(b, .1, 3.232)], -UP)


def fence(m, points, height=1.1, place=at, base=FLOOR):
    """A glass balustrade with posts and a rail through (s, d) points."""
    for a, b in zip(points, points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        p = lambda q, h: place(*(a + (b - a) * q), base + h)
        side = np.cross(p(1, 0) - p(0, 0), UP); side /= np.linalg.norm(side)
        for way in (-1, 1):
            strip(m, "clear", [p(0, .1), p(1, .1)], [p(0, height), p(1, height)], side * way)
        n = max(1, round(np.hypot(*(b - a)) / 1.8))
        for i in range(n + 1):
            m.beam("steel", p(i / n, 0), p(i / n, height), .1, .1, side)
        tube(m, [p(0, height), p(1, height)], .05, 6)


# The masts and stays

def shell(m, s, d, side, y0, y1, r, across, name="round", splay=0., cut=(.06, .76)):
    """Half of a split tube that rises to a point. side is the way it faces along d, or along s if across is set."""
    rows = []
    for t in np.linspace(0, 1, 5):
        c = cut[0] + (cut[1] - cut[0]) * t                               # the cut moves outwards as it rises
        a = np.linspace(-np.arccos(c), np.arccos(c), 9)
        pts = [(np.cos(q) * r + splay, np.sin(q) * r) for q in a]
        rows.append([level(*((s + side * x, d + z) if across else (s + z, d + side * x)), y0 + (y1 - y0) * t - (.35 * (x - splay - c * r) / r if t == 1 else 0)) for x, z in pts])
    rows = np.array(rows)
    n = rows.shape[1]
    core = level(s, d, 0)
    soft = rows - core; soft[..., 1] = 0; soft /= np.linalg.norm(soft, axis=2)[..., None]
    for a in range(len(rows) - 1):
        strip(m, name, rows[a], rows[a + 1], (soft[a, :-1] + soft[a, 1:]).repeat(2, 0), soft[a], soft[a + 1])
        flat = level(*((s - side, d) if across else (s, d - side)), 0) - core
        strip(m, name, rows[a][[0, -1]], rows[a + 1][[0, -1]], flat)
    for end, way in ((rows[-1], 1), (rows[0], -1)):
        fan = np.array([[end[0], end[i], end[i + 1]] for i in range(1, n - 1)])
        m.add(name, fan if np.cross(fan[3][1] - fan[3][0], fan[3][2] - fan[3][0])[1] * way > 0 else fan[:, ::-1])


PLATE_EDGE = [(0, .62), (1.32, 0), (1.12, -.3), (.8, -.55), (.42, -.77), (0, -.8)]
PLATE_RING = PLATE_EDGE + [(-x, y) for x, y in PLATE_EDGE[-2:0:-1]]
STARTS = [(.6, -.62), (.95, -.42), (1.2, -.12)]       # where the stays leave the plate, for the near to the far anchor


def masts(m):
    for side in (-1, 1):
        d = side * MAST_D
        tube(m, [level(MAST, d, y) for y in (DEPTH, GROUND_ROAD + 18, PLATE - .5)], MAST_R, 16)
        tube(m, [level(MAST, d, y) for y in (GROUND_ROAD - .3, GROUND_ROAD + .06)], MAST_R + .12, 12)
        for way in (-1, 1):
            shell(m, MAST, d, way, PLATE - .5, TOP, MAST_R, False)
        sweep(m, "steel", PLATE_RING, [lambda u, v, q=q: level(MAST + u, d + q, PLATE + v) for q in (-.14, .14)])
        for way in (-1, 1):
            for (u, v), far in zip(STARTS, STAYS):
                s = MAST + way * far
                a, b = level(MAST + way * u, d, PLATE + v), at(s, side * ANCHOR_D, ANCHOR_H)
                t = (b - a) / np.linalg.norm(b - a)
                tube(m, [a - t * .15, a + t * .75, a + t * .95], [.1, .1, .065], 7)
                tube(m, [a + t * .9, b - t * 1.0], .055, 5, "dark", False)
                tube(m, [b - t * 1.15, b - t * .95, b + t * .5], [.07, .12, .12], 8)
                # The arm out of the deck that holds the stay
                tube(m, [at(s, side * 1.9, ANCHOR_H - .15), at(s, side * (ANCHOR_D + .22), ANCHOR_H)], .2, 10)
    inner = MAST_D - .3
    for y, r in ((UPPER[0], .22), (UPPER[1], .22), (LOWER[0], .24), (LOWER[1], .24)):
        tube(m, [level(MAST, q * inner, y) for q in (-1, 1)], r, 12, caps=False)
    box(m, "steel", (MAST - .06, MAST + .06), (-inner, inner), (LOWER[1], LOWER[0]))
    for d in (-1.5, 1.5):                              # bearings under the deck
        box(m, "steel", (MAST - .3, MAST + .3), (d - .35, d + .35), (LOWER[0] + .1, float(foot(MAST)) - .6))


# The steps at both ends. Each is a stack of four flights in two lanes, with round landings to the west.
# a is the distance west of the middle of the bridge, b is north of the line between the two lanes.

class Steps:
    INNER, OUTER = .25, 2.1                            # the clear width of a lane
    THICK = .3

    def __init__(self, middle, start, inner, outer, ground, drops, fin):
        self.middle, self.start, self.inner, self.outer, self.ground, self.fin = middle, start, inner, outer, ground, fin
        self.deck = float(foot(middle)) + FLOOR
        fall = np.cumsum(np.array(drops) / sum(drops)) * (self.deck - ground)
        self.landings = [self.deck - q for q in fall[:3]]
        self.post = outer + .5                         # the white column in the round landings
        h = [self.deck, *self.landings, ground]
        # from a, height, to a, height, lane
        self.flights = [(start, h[0], outer, h[1], -1), (outer, h[1], inner, h[2], 1), (inner, h[2], outer, h[3], -1), (outer, h[3], inner, h[4], 1)]

    def at(self, a, b, y):
        return level(self.middle + b, -a, y)

    def slab(self, m, name, shape, b, caps=True):
        """A shape of (a, height), as thick as b says."""
        sweep(m, name, shape, [lambda u, v, q=q: self.at(u, q, v) for q in b], caps)

    def flat(self, m, name, shape, y, caps=True):
        """A shape of (a, b), between two heights."""
        sweep(m, name, shape, [lambda u, v, q=q: self.at(u, v, q) for q in y], caps)

    def build(self, m, far):
        wall = .5 if far else .15
        divide = .25 if far else .08
        rect = lambda a, b: [(a[0], b[0]), (a[1], b[0]), (a[1], b[1]), (a[0], b[1])]
        for a, y, c, z, lane in self.flights:
            lo, hi = sorted((lane * self.INNER, lane * self.OUTER))
            way = np.sign(c - a)
            last = z == self.ground
            end, bottom = (c + way * .5, z + (z - y) / abs(c - a) * .5) if last else (c, z)
            if far:
                self.slab(m, "paving", [(a, y), (end, bottom), (end, bottom - self.THICK - .1), (a, y - self.THICK - .1)], (lo, hi))
            else:
                n = round((y - z) / .165); rise, tread = (y - z) / n, (c - a) / n
                for i in range(1, n + 1):              # each step laps under the next one
                    top = y - rise * i
                    if i == n and not last:            # the landing itself is the last step
                        break
                    self.slab(m, "paving", rect((a + tread * (i - 1), a + tread * i + way * .02), (top - self.THICK, top)), (lo, hi))
            for q in ((lane * self.OUTER, lane * (self.OUTER + wall)), (-divide, divide)):
                low = 1. if last else self.THICK + .1
                self.slab(m, "white", [(a, y - self.THICK - .1), (c, z - low), (c, z + 1.1), (a, y + 1.1)], sorted(q))
        # A level bridge from the deck to the first flight
        edge, lap = 2.52, .05                          # level parts lap over the slopes, so that the floor has no gap
        self.flat(m, "paving", rect((edge - .12, self.start + lap), (-self.OUTER, -self.INNER)), (self.deck - .4, self.deck))
        if self.start - edge > .1:
            for q in ((-self.OUTER - wall, -self.OUTER), (-self.INNER, -self.INNER + 2 * divide)):
                self.flat(m, "white", rect((edge, self.start), q), (self.deck - .4, self.deck + 1.1))
        # Round landings
        n = 9 if far else 17
        turn = np.linspace(-np.pi / 2, np.pi / 2, n)
        curve = lambda r, lap=0: [(self.outer - lap, -r)] + [(self.post + r * np.cos(t), r * np.sin(t)) for t in turn] + [(self.outer - lap, r)]
        for y in (self.landings[0], self.landings[2]):
            self.flat(m, "paving", curve(self.OUTER + .02, lap), (y - .25, y))
            c0, c1 = np.array(curve(self.OUTER)), np.array(curve(self.OUTER + wall))
            if far:
                self.flat(m, "white", [*c0, *c1[::-1]], (y - .25, y + 1.1))
            else:
                soft = np.array([self.at(0, -1, 0)] + [self.at(np.cos(t), np.sin(t), 0) for t in turn] + [self.at(0, 1, 0)]) - self.at(0, 0, 0)
                line = lambda c, h: [self.at(*q, h) for q in c]
                mid = (soft[1:] + soft[:-1]).repeat(2, 0)
                strip(m, "white", line(c1, y - .25), line(c1, y + 1.1), mid, soft, soft)
                strip(m, "white", line(c0, y - .02), line(c0, y + 1.1), -mid, -soft, -soft)
                strip(m, "white", line(c0, y + 1.1), line(c1, y + 1.1), UP); strip(m, "white", line(c0, y - .25), line(c1, y - .25), -UP)
        # The square landing at the other end, open to both lanes, on a post
        y, back = self.landings[1], self.inner - 1.8
        self.flat(m, "paving", rect((back - .02, self.inner + lap), (-self.OUTER - .02, self.OUTER + .02)), (y - .25, y))
        o = self.OUTER
        self.flat(m, "white", [(self.inner, -o), (back, -o), (back, o), (self.inner, o), (self.inner, o + wall), (back - wall, o + wall), (back - wall, -o - wall), (self.inner, -o - wall)], (y - .3, y + 1.1))
        round_ = 8 if far else 14
        disc = lambda a, r: [(a + r * np.cos(q), r * np.sin(q)) for q in np.arange(round_) * 2 * np.pi / round_]
        self.flat(m, "white", disc(back + .3, .28), (self.ground - 1.5, y - .2))
        # The column, split above into two blades like the masts
        split = self.landings[0] + 2.6
        if far:
            self.flat(m, "white", disc(self.post, .47), (self.ground - 1.5, split))
            sweep(m, "white", disc(self.post, .47), [lambda u, v: self.at(u, v, split), lambda u, v: self.at(self.post + (u - self.post) * .8, v * 1.3, sum(self.fin) / 2)])
        else:
            tube(m, [self.at(self.post, 0, y) for y in (self.ground - 1.5, split)], .5, 16, "white")
            for way, top in zip((1, -1), self.fin):
                shell(m, self.middle, -self.post, way, split - .3, top, .5, True, "white", .22, (0, .3))


STEPS = [Steps(1.47, 2.55, 1.5, 4.9, GROUND_SOUTH, (1.62, 2.34, 2.34, 2.34), (DECK + 4.99, DECK + 3.69)),
         Steps(83.45, 5.4, 5.4, 9.55, GROUND_NORTH, (1, 1, 1, 1), (DECK + 5.89, DECK + 3.49))]


# The link to the station, the link to the north lift and the piers

LINK = (46.6, 54.4)                                    # from the mapped outline
LINK_END = 16.85 - ASIDE                                 # the west wall of the generated station
LIFT_LINK, LIFT_END = (76.75, 78.55), -5.85            # to way/170221206
COLUMNS = [(46.3, 8.5), (54.9, 8.5), (46.3, 15.5), (54.9, 15.5)]       # between the tracks


def links(m, far):
    y = float(foot(50.4)) + FLOOR
    box(m, "paving", LINK, (2.4, LINK_END), (y - .5, y))
    if not far:
        for s in LINK:
            box(m, "steel", sorted((s, s + (.12 if s > 50 else -.12))), (2.6, LINK_END), (y - .6, y + .08))
        fence(m, [(LINK[0] + .1, 2.7), (LINK[0] + .1, LINK_END - .1), (LINK[1] - .1, LINK_END - .1), (LINK[1] - .1, 2.7)], place=level, base=y)
        for s in (LINK[0] + .35, LINK[1] - .35):       # the dark panels beside the opening
            box(m, "dark", (s - .3, s + .3), (2.6, 2.75), (y, y + 1.5))
    else:
        for s in ((LINK[0] - .5, LINK[0]), (LINK[1], LINK[1] + .5)):
            box(m, "pane", s, (2.5, LINK_END), (y - .5, y + 1.1))
        box(m, "pane", LINK, (LINK_END - .5, LINK_END), (y, y + 1.1))
    # The roof slopes up to the station, and its edge comes through into the tube.
    lower = [(1.65, y + 3.2), (LINK_END, y + 3.6)]
    thick = .5 if far else .32
    roof = [*lower, (LINK_END, y + 3.6 + thick), (2.6, y + 3.25 + thick)]
    sweep(m, ["dark", "steel", "steel", "steel"], roof, [lambda d, h, s=s: level(s, d, h) for s in (LINK[0] - .25, LINK[1] + .25)], "steel")
    for s, d in COLUMNS:
        inside = s + (.6 if s < 50 else -.6)
        if far:
            box(m, "steel", (s - .3, s + .3), (d - .3, d + .3), (GROUND_NORTH - 1.5, y - .5))
        else:
            tube(m, [level(s, d, h) for h in (GROUND_NORTH - 1.5, y - .5)], .28, 12)
            tube(m, [level(inside, d - 1.5, h) for h in (y, y + 3.35)], .14, 10)
    for d in (8.5, 15.5):
        box(m, "steel", (46.0, 55.2), (d - .25, d + .25), (y - .85, y - .5))

    y = float(foot(LIFT_LINK[0])) + FLOOR
    wall = .5 if far else .12
    box(m, "paving", LIFT_LINK, (LIFT_END, -2.4), (y - .4, y))
    for s in ((LIFT_LINK[0] - wall, LIFT_LINK[0]), (LIFT_LINK[1], LIFT_LINK[1] + wall)):
        box(m, "steel", s, (LIFT_END, -2.5), (y - .4, y + 1.15))
    box(m, "steel", (LIFT_LINK[0] - wall, LIFT_LINK[1] + wall), (LIFT_END - .5, LIFT_END), (y - .4, y + 2.8))
    if not far:                                        # the doors of the lift
        box(m, "dark", (77.0, 78.3), (LIFT_END, LIFT_END + .04), (y, y + 2.1))
    box(m, "steel", (LIFT_LINK[0] - wall, LIFT_LINK[1] + wall), (LIFT_END, -2.2), (y + 2.8, y + (3.3 if far else 2.95)))


def piers(m, far):
    # North: a tapered column with a head like a crescent
    s, w = 79.6, .45
    top = float(foot(s)) - .72
    arc = np.linspace(np.pi * 1.06, np.pi * 1.94, 5 if far else 11)
    head = [(2.05 * np.cos(q), top + .55 + 1.65 * np.sin(q)) for q in arc] + [(1.6, top + .12), (.9, top - .3), (0, top - .42), (-.9, top - .3), (-1.6, top + .12)]
    sweep(m, "paving", head, [lambda u, v, q=q: level(s + q, u, v) for q in (-w, w)])
    ring = lambda a, b, y: lambda u, v: level(s + v * b, u * a, y)
    square = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    sweep(m, "paving", square, [ring(.75, .5, GROUND_NORTH - 1.5), ring(.5, .4, top - .8)])
    box(m, "dark", (s - .3, s + .3), (-.3, .3), (top - .5, top + .1))
    # South: out of sight in every photo, so this is a guess.
    box(m, "paving", (.3, 1.4), (.95, 2.15), (GROUND_SOUTH - 1.5, float(foot(1)) - .5))


# The simple file. Its walls stand upright outside the paving, and it has the same openings.

def far_deck(m):
    rows = lambda a, b: [lambda d, h, s=s: at(s, d, h) for s in spans(a, b, 14)]
    body = [(2.5, FLOOR), (2.5, -.32), (1.5, -.72), (0, -.86), (-1.5, -.72), (-2.5, -.32), (-2.5, FLOOR)]
    sweep(m, ["steel"] * 6 + ["paving"], body, rows(S0, S1), "steel")
    knee = 2.12                                        # where the wall ends inside and the roof begins
    outer = [tuple(bent(k, .03)) for k in (W_BAR, W_CUT + 1, 7, E_CUT - 1, E_BAR)]
    roof = [*outer, (HALF, knee), (1.0, 3.15), (-1.0, 3.15), (-HALF, knee)]
    sweep(m, ["vault"] * 4 + ["pane"] * 5, roof, rows(rib(FIRST), rib(LAST)), "pane")
    for side in (-1, 1):
        runs = [(max(a, rib(FIRST)), min(b, rib(LAST))) for a, b in gaps(side < 0)]
        for a, b in runs:
            if side > 0 and a < rib(0):
                a = rib(0)
            shape = [(HALF, FLOOR), (2.5, FLOOR), (2.5, 1.7), tuple(np.abs(outer[-1])), (HALF, knee)]
            sweep(m, ["pane", "pane", "vault", "pane", "pane"], [(side * d, h) for d, h in shape], rows(a, b))
    low = float(foot(0)) + FLOOR
    box(m, "pane", (rib(FIRST), rib(0)), (HALF, 2.5), (low - .1, low + 1.15))
    for a, b, h in ((S0 - .35, S0 + .15, float(foot(S0))), (S1 - .4, S1 + .1, float(foot(S1)))):
        box(m, "pane", (a, b), (-2.5, 2.5), (h + FLOOR - .3, h + FLOOR + 1.1))


def far_masts(m):
    a = np.arange(8) * np.pi / 4 + np.pi / 8
    for side in (-1, 1):
        d = side * MAST_D
        ring = [(MAST_R * 1.06 * np.cos(q), MAST_R * 1.06 * np.sin(q)) for q in a]
        sweep(m, "steel", ring, [lambda u, v, y=y: level(MAST + u, d + v, y) for y in (DEPTH, PLATE - .5)])
        sweep(m, "steel", ring, [lambda u, v: level(MAST + u, d + v, PLATE - .5), lambda u, v: level(MAST + u * .68, d + v, TOP - .2)])
        sweep(m, "steel", [PLATE_RING[i] for i in (0, 1, 3, 5, 7, 9)], [lambda u, v, q=q: level(MAST + u, d + q, PLATE + v) for q in (-.25, .25)])
    inner = MAST_D - .3
    for y in UPPER:
        box(m, "steel", (MAST - .25, MAST + .25), (-inner, inner), (y - .22, y + .22))
    box(m, "steel", (MAST - .25, MAST + .25), (-inner, inner), (LOWER[1] - .24, LOWER[0] + .24))


if __name__ == "__main__":
    here = Path(__file__).with_suffix("")
    m = Parts(MATERIALS)
    deck(m); vault(m); rails(m); masts(m); links(m, False); piers(m, False)
    for i in range(FIRST, LAST + 1):
        hoop(m, i)
    for steps in STEPS:
        steps.build(m, False)
    fence(m, [(S0 + .1, -2.4), (S0 + .1, 2.4), (rib(0) - .1, 2.4)])
    fence(m, [(S1 - .15, 2.4), (S1 - .15, -2.4)])
    m.save(f"{here}.glb", SMOOTH)
    m = Parts(FAR)
    far_deck(m); far_masts(m); links(m, True); piers(m, True)
    for steps in STEPS:
        steps.build(m, True)
    m.save(f"{here}-far.glb")
