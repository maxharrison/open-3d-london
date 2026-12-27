"""Crossrail Place, Canary Wharf. The building is a straight tunnel of timber, so everything is drawn in its own axes:
u runs east from the west edge of the OSM outline, v runs north from the middle line, y is up from the quay.
Shape and pitch of the lattice come from cameras fitted to eight photos, scaled to OSM.
"""
import json
import struct
from pathlib import Path

import numpy as np
import shapely as s
from scipy.interpolate import CubicSpline

from kit import Model

POINT = 537681, 180437
WEST, EAST = np.array([537546.5, 180457.2]), np.array([537825.3, 180416.45])  # middles of the two ends of the outline
LENGTH = np.linalg.norm(EAST - WEST)
ALONG = (EAST - WEST) / LENGTH
NORTH = np.array([-ALONG[1], ALONG[0]])

QUAY, WATER, DEEP = 0., -1.9, -10.6    # the quay lies 6.1 m above sea level in the survey, and the dock at 4.2 m
SURVEY = 23.4 / 25.7                   # the heights below come from photos. The survey has the ridge 23.4 m above the quay.
UPPER, GARDEN = 5.0, 13.2              # floors of the upper mall and of the garden
SOFFIT = 11.6                          # underside of the garden floor
RIDGE = 25.7
BULGE = .65

# The lattice: 40 bays, 14 rows. Outer nodes of half a section from the foot to the ridge, as (v, y).
BAYS = 40
TIP = -18.02
PITCH = (LENGTH - 2 * TIP) / BAYS
HALF = np.array([(16.5, 3.8), (17.05, 7.8), (16.9, 11.8), (15.6, 15.8), (12.9, 19.7), (9.3, 22.8), (4.9, 24.7), (0, RIDGE - BULGE)])
TOP = 7
RING = np.array([*(HALF * [-1, 1]), *HALF[-2::-1]])   # level 0 is the south foot, 7 the ridge, 14 the north foot
CUT = [.6, .8, 1.0, 1.1, 1.0, .7, .6, 1.3]            # how far the hoop cuts into the first bay, by level
LOW_END = 10.5                                        # the two lowest rows stop here, counted in bays from the tip
GAP = 183.5, 208.5                                    # Great Wharf Bridge
PASSAGE = 25.9, 33.5                                  # upper passage between the two foot bridges
LEDGE = 18.4
CLEAR, CLEAR_LOW = 11., 5.                            # the see-through cushions of the hoops end this far from the end of the building
# Platforms round the building at quay level, west and east of the road. They follow the OSM outline along the sides.
DECKS = ([(0, LEDGE), (0, -LEDGE), (17.4, -LEDGE), (17.4, -17), (34.2, -17), (34.2, -19.5), (GAP[0], -19.5), (GAP[0], 17.6), (24, 17.6), (24, LEDGE)],
         [(GAP[1], 17.6), (GAP[1], -19.3), (217.6, -19.3), (217.6, -16.8), (253, -16.8), (253, -LEDGE), (LENGTH, -LEDGE), (LENGTH, LEDGE), (LENGTH - 24, LEDGE), (LENGTH - 24, 17.6)])

MATERIALS = {   # eight at most, so several parts share one
    "film": (0xAAB0B4, .25, .36), "timber": (0xB59C80, 0, .75), "steel": (0x969EA3, .2, .5), "bronze": (0xACA295, .1, .65),
    "dark": (0x524E4A, .1, .7), "glass": (0x6F8790, .1, .1), "clear": (0xC9D2D6, 0, .12), "leaf": (0x465A33, 0, .9)}


def place(p, turn=False):
    """(u, v, y) to model axes. turn moves the west end to the east end."""
    p = np.asarray(p, float)
    u, v = (LENGTH - p[..., 0], -p[..., 1]) if turn else (p[..., 0], p[..., 1])
    e = WEST + u[..., None] * ALONG + v[..., None] * NORTH - POINT
    y = p[..., 2]
    return np.stack([e[..., 0], np.where(y > 0, y * SURVEY, y), -e[..., 1]], -1)


class Draw:
    """The kit's model, addressed in building axes."""
    def __init__(self, model, turn=False):
        self.m, self.turn = model, turn

    def tris(self, name, t, out=None):
        """Triangles in building axes. out is the direction they face, one for all or one each."""
        t = np.asarray(t, float).reshape(-1, 3, 3)
        w = place(t, self.turn)
        if out is not None:
            d = place(np.broadcast_to(np.asarray(out, float), (len(t), 3)), self.turn) - place(np.zeros(3), self.turn)
            n = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])
            bad = np.einsum("ij,ij->i", n, d) < 0
            w[bad] = w[bad][:, ::-1]
        self.m.add(name, w)

    def poly(self, name, ring, out):
        ring = np.asarray(ring, float)
        self.tris(name, [[ring[0], ring[i], ring[i + 1]] for i in range(1, len(ring) - 1)], out)

    def hexa(self, name, corners, skip=()):
        self.m.hexa(name, place(corners, self.turn), skip)

    def box(self, name, u0, u1, v0, v1, y0, y1, skip=()):
        """skip: 0 bottom, 1 top, 2 low v, 3 high u, 4 high v, 5 low u."""
        self.hexa(name, [(u0, v0, y0), (u1, v0, y0), (u1, v1, y0), (u0, v1, y0), (u0, v0, y1), (u1, v0, y1), (u1, v1, y1), (u0, v1, y1)], skip)

    def bar(self, name, a, b, width, depth, out, drop=0, skip=(0, 1)):
        """A bar from a to b. Its outer face lies drop below the line, and it is depth deep."""
        a, b, out = (np.asarray(q, float) for q in (a, b, out))
        d = b - a
        out = out - d * (out @ d) / (d @ d); out /= np.linalg.norm(out)
        side = np.cross(d, out); side *= width / 2 / np.linalg.norm(side)
        t0, t1 = -out * (drop + depth), -out * drop
        self.hexa(name, [a - side + t0, a + side + t0, a + side + t1, a - side + t1,
                         b - side + t0, b + side + t0, b + side + t1, b - side + t1], skip)

    def slab(self, name, ring, y0, y1, under=True, top=None):
        """Extrude a (u, v) ring."""
        q = s.geometry.polygon.orient(s.Polygon(ring))
        c = np.asarray(q.exterior.coords)
        for a, b in zip(c, c[1:]):
            self.poly(name, [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], (b[1] - a[1], a[0] - b[0], 0))
        for t in s.get_parts(s.constrained_delaunay_triangles(q)):
            f = np.asarray(t.exterior.coords)[:3]
            self.tris(top or name, [[(*p, y1) for p in f]], (0, 0, 1))
            if under:
                self.tris(name, [[(*p, y0) for p in f]], (0, 0, -1))

    def tube(self, name, path, r, sides=8, ends=False):
        path = np.asarray(path, float)
        way = np.gradient(path, axis=0); way /= np.linalg.norm(way, axis=1)[:, None]
        ref = np.array([1., 0, 0]) if abs(way[:, 0]).max() < .95 else np.array([0, 0, 1.])
        a = np.cross(way, ref); a /= np.linalg.norm(a, axis=1)[:, None]
        b = np.cross(way, a)
        k = np.arange(sides + 1) * 2 * np.pi / sides
        rows = path[:, None] + r * (np.cos(k)[None, :, None] * a[:, None] + np.sin(k)[None, :, None] * b[:, None])
        out = (rows - path[:, None])
        A, B, C, D = rows[:-1, :-1], rows[1:, :-1], rows[1:, 1:], rows[:-1, 1:]
        o = (out[:-1, :-1] + out[:-1, 1:]).reshape(-1, 3)
        self.tris(name, np.stack([A, B, C], 2), o); self.tris(name, np.stack([A, C, D], 2), o)
        if ends:
            for row, d in ((rows[0], -way[0]), (rows[-1], way[-1])):
                self.poly(name, row[:-1], d)


# ---- The shell -------------------------------------------------------------------------------------------------------
def normal(level):
    """Outward normal of the section at a node, as (v, y)."""
    a, b = RING[max(level - 1, 0)], RING[min(level + 1, 14)]
    t = b - a
    return np.array([-t[1], t[0]]) / np.hypot(*t)


def cut(level):
    return CUT[min(level, 14 - level)]


def first(level):
    """Bays from the tip to the first node of a level."""
    return (abs(TOP - level)) / 2


def node(level, g, drop=0.):
    """A node at g bays from the west tip of the grid, drop metres inside the skin."""
    u = TIP + PITCH * g
    if g <= first(level) + 1e-6:
        u += cut(level)
    if g >= BAYS - first(level) - 1e-6:
        u -= cut(level)
    v, y = RING[level] - normal(level) * drop
    return np.array([u, v, y])


def out_at(level):
    v, y = normal(level)
    return np.array([0, v, y])


def triangles():
    """All triangles of the lattice as ((level, g), ...) with the row, whether it points up the slope, and its middle in bays."""
    found = []
    for row in range(14):
        south = row < TOP
        low, high = (row, row + 1) if south else (row + 1, row)     # low is nearer the ground
        a, b = first(low), BAYS - first(low)
        for g in np.arange(a, b, 1.):                               # base on the low line, apex above
            found.append((((low, g), (low, g + 1), (high, g + .5)), row, True, g + .5))
        a, b = first(high), BAYS - first(high)
        for g in np.arange(a, b, 1.):
            if g + .5 < first(low) - .01 or g + .5 > BAYS - first(low) + .01:
                continue
            found.append((((high, g), (high, g + 1), (low, g + .5)), row, False, g + .5))
    return found


HOLE = 10.4, 29.6                                                   # the opening over the garden, in bays


def crossing(level, g):
    """Whether two white beams cross at a node of the sixth line. They do at every second node, half a diamond apart on
    the two sides."""
    return round(g - .5) % 2 == (0 if level == 8 else 1)


def state(row, up, mid):
    """What fills a triangle: film, none (nothing there), open, hood (a deep dark vent) or louvre."""
    rise = min(row, 13 - row)
    south, side = row < TOP, mid if mid < BAYS / 2 else BAYS - mid
    west = mid < BAYS / 2
    if rise < 2:
        if side > LOW_END + .01:
            return "none"
        # The way in for the two foot bridges is the hexagon round one node of the second line, west only.
        if west and hexagon(row, up, mid):
            return "open"
        if not west and south and rise == 1 and ((not up and side in (5, 7)) or (up and side == 7.5)):
            return "louvre"
        return "film"
    if rise == 2:
        if not up and 3 < side < 10:
            return "open" if west and south and side < 7 else "hood"
        if up and west and south and side in (4, 5, 6):
            return "open"
        return "film"
    if row in (6, 7) and not up and side == 1.5:
        return "louvre"
    if HOLE[0] < mid < HOLE[1]:
        if row in (6, 7, 8):
            return "open"
        if row == 9 and not up:
            return "open"
        if row == 5 and not (up and crossing(6, mid)):
            return "open"
    return "film"


def hexagon(row, up, mid):
    """Triangles that touch the node of the second line at u = 29.7."""
    g = 6.
    rise = min(row, 13 - row)
    return abs(mid - g) < .1 if (rise == 0 and up) or (rise == 1 and not up) else abs(mid - g) < .6 if rise in (0, 1) else False


CUSHIONS = {"film": [], "clear": []}                      # normals of the cushions, in the order they are drawn


def open_air(row, corners):
    """Whether a cushion belongs to the open hoop: between the edge and the building that starts behind it. Those are
    see-through."""
    u = np.mean([q[0] for q in corners])
    rise = min(row, 13 - row)
    return min(u, LENGTH - u) < (0 if rise < 2 else CLEAR_LOW if rise == 2 else CLEAR)


def fill(d, name, corners, out, lift=BULGE):
    """A cushion: raised in the middle, flat along its edges. The inside is a flat sheet."""
    p = np.array(corners)
    middle = p.mean(0)
    size = min(1, np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2 / 17)
    q = p * .5 + middle * .5 + out * lift * .74 * size
    top = middle + out * lift * size
    t = []
    for i in range(3):
        j = (i + 1) % 3
        t += [[p[i], p[j], q[j]], [p[i], q[j], q[i]], [q[i], q[j], top]]
    t = np.array(t)
    face = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    if face.sum(0) @ out < 0:
        t, face = t[:, ::-1], -face
    # One normal for each corner, shared by the faces of this cushion only, so that it looks round.
    keys = t.reshape(-1, 3).round(4)
    n = np.array([face[(abs(t - k) < 1e-3).all(2).any(1)].sum(0) for k in keys])
    n /= np.linalg.norm(n, axis=1)[:, None]
    if name == "clear":
        # One sheet towards the inside. Three more towards the outside, where the cushions look milky.
        flat = p if np.cross(p[1] - p[0], p[2] - p[0]) @ out > 0 else p[::-1]
        t = np.concatenate([t, [flat - out * h for h in (.03, .06, .09)], [flat[::-1] - out * .12]])
        n = np.vstack([n, [out] * 9, [-out] * 3])
    else:
        flat = p if np.cross(p[1] - p[0], p[2] - p[0]) @ out < 0 else p[::-1]
        t, n = np.concatenate([t, [flat - out * .12]]), np.vstack([n, [-out] * 3])
    d.tris(name, t)
    CUSHIONS[name].append(place(n, d.turn) - place(np.zeros(3), d.turn))


def lattice(d):
    """Cushions, frames and beams."""
    edges = {}
    for tri, row, up, mid in triangles():
        what = state(row, up, mid)
        if what == "none":
            continue
        out = (out_at(row) + out_at(row + 1)); out /= np.linalg.norm(out)
        p = [node(*k) for k in tri]
        end = LOW_END if mid < BAYS / 2 else BAYS - LOW_END
        rise = min(row, 13 - row)
        if rise < 2 and abs(mid - end) < .01:           # cut in half where the low rows stop
            x = TIP + PITCH * end
            inner = min(range(2), key=lambda i: abs(p[i][0] - LENGTH / 2))
            p[inner] = np.array([x, *p[inner][1:]])
        for i in range(3):
            key = tuple(sorted((tri[i], tri[(i + 1) % 3])))
            edges.setdefault(key, []).append((what, p[i], p[(i + 1) % 3], out, p[(i + 2) % 3]))
        if what == "film":
            fill(d, "clear" if open_air(row, p) else "film", p, out)
        elif what in ("hood", "louvre"):
            vent(d, p, out, 1.3 if what == "hood" else .35, 5)
    for (a, b), sides in edges.items():
        beam(d, a, b, sides)


def vent(d, p, out, depth, slats):
    """A triangular opening with pale sides and dark louvres at the back."""
    middle = np.mean(p, 0)
    p = [q + (middle - q) * .14 for q in p]                         # clear of the beams
    back = [q - out * depth for q in p]
    for i in range(3):
        j = (i + 1) % 3
        d.poly("steel", [p[i], p[j], back[j], back[i]], middle - (p[i] + p[j]) / 2)
    if p[0][2] > 20:                                                # beside the ridge the bars are open to the sky
        for k in range(7):
            f, g = (k + .25) / 7.4, (k + .7) / 7.4
            bar = [back[0] + (back[2] - back[0]) * f, back[1] + (back[2] - back[1]) * f, back[1] + (back[2] - back[1]) * g, back[0] + (back[2] - back[0]) * g]
            d.poly("steel", bar, out); d.poly("steel", [b - out * .05 for b in bar], -out)
        return
    d.tris("dark", [back], out)
    base, apex = (back[0], back[1]), back[2]
    for k in range(slats):
        f = (k + .4) / (slats + .3)
        a, b = base[0] + (apex - base[0]) * f, base[1] + (apex - base[1]) * f
        w = (apex - (base[0] + base[1]) / 2) * .055
        d.poly("steel", [a + out * .12, b + out * .12, b + w + out * .12, a + w + out * .12], out)


def beam(d, a, b, sides):
    """One member: timber inside, a pale frame outside. White where it borders the opening over the garden."""
    what = [q[0] for q in sides]
    _, p, q, out, _ = sides[0]
    if all(abs(k[1] - first(k[0])) < .1 or abs(BAYS - first(k[0]) - k[1]) < .1 for k in (a, b)):
        return                                            # the hoop has its own curved beam
    crown = [(w == "open" and min(x[1][2], x[2][2]) > 18.5) for w, x in zip(what, sides)]
    if len(sides) == 2 and all(crown):                    # inside the opening only some diagonals stay
        if a[0] == b[0]:
            return
        ends = [k for k in (a, b) if k[0] in (6, 8)]
        if not crossing(*ends[0]):
            return
        d.bar("film", p, q, .42, .95, out, 0, (0, 1))
        return
    if len(sides) == 2 and all(w == "open" for w in what) and min(p[2], q[2]) < 11:
        return                                            # inside the way in
    o = np.sum([x[3] for x in sides], 0); o /= np.linalg.norm(o)
    d.bar("timber", p, q, .34, .95, o, .14, (0, 1, 4))
    d.bar("steel", p, q, .22, .16, o, -.05, (0, 1, 2))
    # Cladding on every side that faces an opening, a vent or the open air.
    faces = [(np.asarray(x[4]) - (p + q) / 2, "steel" if w == "hood" else "film") for w, x in zip(what, sides) if w in ("open", "hood")]
    if len(sides) == 1:
        faces.append(((p + q) / 2 - np.asarray(sides[0][4]), "steel"))
    for to, name in faces:
        side = np.cross(q - p, o); side /= np.linalg.norm(side)
        side = side if side @ to > 0 else -side
        e = side * .23
        d.poly(name, [p + e, q + e, q + e - o * 1.1, p + e - o * 1.1], side)


def rim():
    """The edge of the shell from the south foot over the tip to the north foot, as a smooth line."""
    p = np.array([node(l, first(l)) for l in range(15)])
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    f = CubicSpline(t, p)
    return f, t


def hoop(d, segments=52, sides=8):
    f, t = rim()
    x = np.linspace(-1, 1, segments + 1)
    x = (x * (1 + .5 * x ** 2) / 1.5 + 1) / 2 * t[-1]                # shorter steps round the tip
    edge = f(x)
    chord = np.array([np.interp(x, t, [node(l, first(l))[k] for l in range(15)]) for k in range(3)]).T
    n = np.array([np.interp(x, t, [out_at(l)[k] for l in range(15)]) for k in range(3)]).T
    n /= np.linalg.norm(n, axis=1)[:, None]
    way = np.gradient(edge, axis=0); way /= np.linalg.norm(way, axis=1)[:, None]
    away = np.cross(way, n); away *= -np.sign(away[:, :1])          # in the skin, away from the building
    centre = edge + away * .8 - n * .45
    d.tube("steel", centre, .4, sides, True)
    # A pale band closes the gap above, and a timber beam follows the edge.
    A, B = chord + n * .03, centre + n * .37
    for i in range(segments):
        d.poly("steel", [A[i], A[i + 1], B[i + 1], B[i]], n[i])
        d.bar("timber", edge[i] + away[i] * .1, edge[i + 1] + away[i + 1] * .1, .3, .85, n[i], .3, (0, 1))
    for l in range(1, 14):
        at = lambda q: np.array([np.interp(t[l], x, q[:, k]) for k in range(3)])
        d.bar("steel", at(edge), at(centre), .16, .3, at(n), .35)


def lattice_nodes(d):
    """Dark steel joints, only where one looks up at them."""
    for l in range(2, 13):
        for k in range(1, 4):
            for g in (first(l) + k, BAYS - first(l) - k):
                p, o = node(l, g, .55), out_at(l)
                d.bar("dark", p - o * .56, p - o * .5 + o * .62, .5, .5, (1, 0, 0), -.25, (1,))


# ---- The two ends ----------------------------------------------------------------------------------------------------
FOOT, KNEE, LIP = (1.4, 15.9, .0), (6.2, 16.1, 7.7), (2.4, 12.7, 12.0)
INNER = 12.1                                 # half width of the wide stairs in the middle
LANDING = 5.2, 3.5                           # front edge of the landing above them


def stripes(d, bottom, top, count, share=.46, thick=.16, name="bronze"):
    """Pale treads across a slanted face from the edge bottom (a, b) to the edge top (c, d), over a dark face."""
    a, b, c, e = (np.asarray(q, float) for q in (*bottom, *top))
    out = np.cross(b - a, c - a); out /= np.linalg.norm(out)
    out = out if out[0] < 0 else -out
    d.poly("dark", [a, b, e, c], out)
    for k in range(count):
        f, g = (k + .12) / count, (k + .12 + share) / count
        q = [a + (c - a) * f, b + (e - b) * f, b + (e - b) * g, a + (c - a) * g]
        if np.linalg.norm(q[0] - q[1]) < .3:
            continue
        d.hexa(name, [*q, *[x + out * thick for x in q]], (0,))


def rounded(a0, a1, b0, b1, r, n=4):
    """A rectangle with round corners, anticlockwise."""
    t = np.linspace(0, np.pi / 2, n + 1)
    ring = []
    for k, (ca, cb) in enumerate(((a1 - r, b1 - r), (a0 + r, b1 - r), (a0 + r, b0 + r), (a1 - r, b0 + r))):
        ring += [(ca + r * np.cos(x + k * np.pi / 2), cb + r * np.sin(x + k * np.pi / 2)) for x in t]
    return np.array(ring)


def end(d, umbrella):
    """The stepped base, the dark panels, the terrace and the restaurant of one end."""
    fu, fv, _ = FOOT; ku, kv, ky = KNEE; lu, lv, ly = LIP; tu, ty = LANDING
    back = 9.2                                                      # foot of the dark panels
    top = GARDEN + .3
    # Wide stairs in the middle, the landing and the dark recess.
    stripes(d, [(fu, -INNER, 0), (fu, INNER, 0)], [(tu, -INNER, ty), (tu, INNER, ty)], 6)
    d.poly("bronze", [(tu - .15, -INNER, ty + .02), (tu - .15, INNER, ty + .02), (back + .3, INNER, ty + .02), (back + .3, -INNER, ty + .02)], (0, 0, 1))
    a, b = np.array([back - .3, 0, ty]), np.array([4.6, 0, ly - .5])           # the slanted plane
    lean = b - a; reach = np.linalg.norm(lean); lean /= reach
    out = np.array([-lean[2], 0, lean[0]]); out = out if out[0] < 0 else -out
    at = lambda q, h, k=0.: a + np.array([0, q, 0]) + lean * h + out * k
    d.poly("dark", [at(-INNER - .9, 0), at(INNER + .9, 0), at(INNER + .9, reach), at(-INNER - .9, reach)], out)
    d.poly("dark", [(4.6, -INNER - .9, ly - .5), (4.6, INNER + .9, ly - .5), (lu + .25, INNER + .9, ly - .1), (lu + .25, -INNER - .9, ly - .1)], (0, 0, -1))
    for c in (-8.25, 0, 8.25):
        ring, hole = rounded(c - 3.95, c + 3.95, .15, reach - .5, 1.1), rounded(c - 3.5, c + 3.5, .6, reach - 1.0, .8)
        n = len(ring)
        for i in range(n):
            j = (i + 1) % n
            p, q, r, w = at(*ring[i], .5), at(*ring[j], .5), at(*hole[j], .5), at(*hole[i], .5)
            d.poly("bronze", [p, q, r, w], out)
            m = at(c, reach / 2)
            d.poly("bronze", [at(*ring[i]), at(*ring[j]), q, p], (p + q) / 2 - m)
            d.poly("bronze", [at(*hole[i], .1), at(*hole[j], .1), r, w], m - (r + w) / 2)
        for k in range(20):
            h = .8 + k * (reach - 1.9) / 20
            d.poly("bronze", [at(c - 3.42, h, .14), at(c + 3.42, h, .14), at(c + 3.42, h + .06, .14), at(c - 3.42, h + .06, .14)], out)
    for z in (-1, 1):
        # Striped wings: up to the knee they lean in, above it they lean out to the lip as a triangle.
        iu = np.interp(ky, [0, ky], [fu, ku])
        stripes(d, [(fu, z * INNER, 0), (fu, z * fv, 0)], [(iu, z * INNER, ky), (iu, z * kv, ky)], 13)
        stripes(d, [(ku, z * INNER, ky), (ku, z * kv, ky)], [(lu + .5, z * (INNER + .1), ly), (lu + .5, z * (lv - .1), ly)], 8, .46, .12)
        for p, q in (((fu, z * fv, 0), (ku, z * kv, ky)), ((ku, z * kv, ky), (lu, z * lv, ly)), ((fu, z * INNER, 0), (iu, z * INNER, ky)), ((iu, z * INNER, ky), (lu + .5, z * INNER, ly))):
            d.bar("bronze", p, q, .5, .5, (-1, 0, .3), -.32)
        # The wall between a wing and the recess.
        d.poly("dark", [(fu + .1, z * INNER, .1), (iu, z * INNER, ky), (lu + .5, z * INNER, ly), (back, z * INNER, ly), (back, z * INNER, 0)], (0, -z, 0))
        # The side: upright below the knee, folded in above it.
        d.poly("bronze", [(fu, z * fv, 0), (13.2, z * fv, 0), (13.2, z * kv, ky), (ku, z * kv, ky)], (0, z, 0))
        d.poly("bronze", [(ku, z * kv, ky), (13.2, z * kv, ky), (13.2, z * 15.4, ly + .3), (8.2, z * 15.0, ly + .3), (lu, z * lv, ly)], (-.2, z, .1))
        d.poly("bronze", [(lu, z * lv, ly), (8.2, z * 15.0, ly + .3), (8.2, z * 15.0, top), (lu, z * lv, top)], (-1, z, 0))
        d.poly("bronze", [(8.2, z * 15.0, ly + .3), (13.2, z * 15.4, ly + .3), (13.2, z * 15.4, top), (8.2, z * 15.0, top)], (0, z, 0))
        for h in (1.55, 3.1, 4.65, 6.2):
            x = fu + (ku - fu) * h / ky
            d.box("dark", x + .3, 13.1, *sorted((z * (fv + .1), z * (fv + (kv - fv) * h / ky + .03))), h, h + .09, (3, 5))
        # A small stair with rails up to the landing, and the rod that holds the hoop.
        for q in (z * (INNER - 1.7), z * (INNER - .6)):
            d.bar("steel", (fu - .3, q, .25), (tu, q, ty + .2), .12, .3, (-1, 0, 1), -.1)
            d.bar("steel", (fu - .5, q, 1.2), (tu, q, ty + 1.15), .1, .1, (-1, 0, 1))
        for k in range(9):
            f = (k + .5) / 9
            d.box("steel", fu - .5 + (tu - fu) * f, fu - .1 + (tu - fu) * f, *sorted((z * (INNER - 1.7), z * (INNER - .6))), ty * f + .32, ty * f + .42, (0,))
        d.bar("bronze", (7.6, z * 15.6, 10.6), (4.4, z * 16.3, 11.2), .22, .22, (0, 0, 1))
    # Lip and terrace.
    d.poly("bronze", [(lu, -lv, ly), (lu, lv, ly), (lu, lv, top), (lu, -lv, top)], (-1, 0, 0))
    d.poly("bronze", [(lu - .02, -lv, top - .35), (lu - .02, lv, top - .35), (lu - .02, lv, top), (lu - .02, -lv, top)], (-1, 0, 0))
    d.poly("bronze", [(lu, -lv, ly), (lu, lv, ly), (lu + .6, lv - .4, ly), (lu + .6, .4 - lv, ly)], (0, 0, -1))
    d.poly("bronze", [(lu, -lv, top - .1), (lu, lv, top - .1), (8.2, 15.0, top - .1), (13.2, 15.4, top - .1), (13.2, -15.4, top - .1), (8.2, -15.0, top - .1)], (0, 0, 1))
    rail(d, [(lu + .2, -lv + .2), (lu + .2, lv - .2)], top, 1.9)
    for z in (-1, 1):
        rail(d, [(lu + .2, z * (lv - .2)), (8.2, z * 14.8)], top, 2)
    rail(d, [(tu, -INNER + 1.9), (tu, INNER - 1.9)], ty, 1.9)
    # The restaurant: a glass room with round corners and a ribbed box on its roof.
    room, box = rounded(9.2, 46, -11.6, 11.6, 2.5, 3), rounded(10.6, 45, -7.6, 7.6, 2.2, 5)
    walls(d, "glass", room, GARDEN, 16.5)
    d.slab("dark", rounded(8.9, 46.3, -11.9, 11.9, 2.7, 3), 16.5, 17.2)
    walls(d, "dark", box, 17.2, 21.2)
    for k in range(13):
        h = 17.35 + k * .305
        walls(d, "steel", rounded(10.42, 45.18, -7.78, 7.78, 2.4, 5), h, h + .11, True)
    d.slab("dark", box, 21.15, 21.3, False)
    for i in range(0, len(room)):
        p, q = room[i], room[(i + 1) % len(room)]
        for k in range(max(1, round(np.hypot(*(q - p)) / 3))):
            w = p + (q - p) * k / max(1, round(np.hypot(*(q - p)) / 3))
            o = w - [27, 0]; o = o / np.hypot(*o)
            d.bar("dark", (*w, GARDEN), (*w, 16.5), .14, .14, (*o, 0), -.06, (0, 1))
    for q in (-6.5, 0, 6.5):
        k = np.arange(8) * np.pi / 4
        c = np.stack([5.9 + 1.9 * np.cos(k), q + 1.9 * np.sin(k), np.full(8, 15.9)], -1)
        for i in range(8):
            d.tris(umbrella, [[c[i], c[(i + 1) % 8], (5.9, q, 16.5)]], (0, 0, 1))
            d.tris(umbrella, [[c[i], c[(i + 1) % 8], (5.9, q, 16.3)]], (0, 0, -1))
        d.box("dark", 5.84, 5.96, q - .06, q + .06, top - .1, 16.4, (0, 1))
    for q in (-10.6, 10.6):
        bush(d, 5.6, q, top + 1.0, 1.1); d.box("dark", 5, 6.2, q - .6, q + .6, top - .1, top + .5, (0,))


def walls(d, name, ring, y0, y1, caps=False):
    """Upright faces round a (u, v) ring that runs anticlockwise."""
    ring = np.asarray(ring); c = ring.mean(0)
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        o = np.array([b[1] - a[1], a[0] - b[0]])
        if np.hypot(*o) < 1e-6:
            continue
        o = o if o @ ((a + b) / 2 - c) > 0 else -o
        d.poly(name, [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], (*o, 0))


def rail(d, line, y, pitch=2.4, h=1.1):
    """Posts with a top rail and a wire."""
    line = np.asarray(line, float)
    for a, b in zip(line, line[1:]):
        n = max(1, round(np.hypot(*(b - a)) / pitch))
        o = (b[1] - a[1], a[0] - b[0], 0)
        for k in range(n + 1):
            p = a + (b - a) * k / n
            d.bar("steel", (*p, y), (*p, y + h), .1, .1, o)
        for q in (h, h * .55):
            d.bar("steel", (*a, y + q), (*b, y + q), .1, .1, (0, 0, 1))


def bush(d, u, v, y, r, flat=.8):
    """A lump of leaves: a twisted eight-sided ball."""
    k = np.arange(6) * np.pi / 3
    low = np.stack([u + r * .8 * np.cos(k + u), v + r * .8 * np.sin(k + u), np.full(6, y - r * flat * .5)], -1)
    high = np.stack([u + r * np.cos(k + .5 + u), v + r * np.sin(k + .5 + u), np.full(6, y + r * flat * .25)], -1)
    top = np.array([u, v, y + r * flat])
    c = np.array([u, v, y])
    t = []
    for i in range(6):
        j = (i + 1) % 6
        t += [[low[i], low[j], high[i]], [low[j], high[j], high[i]], [high[i], high[j], top]]
    d.tris("leaf", t, np.mean(np.array(t), 1) - c)


def fern(d, u, v, y, h, r=2.0):
    """A tree fern: a dark trunk with a crown of fronds that arch over."""
    d.box("dark", u - .16, u + .16, v - .16, v + .16, y, y + h, (0, 1))
    for i in range(8):
        a = i * np.pi / 4 + u
        o, w = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0]) * .38
        c = np.array([u, v, y + h])
        m, e = c + o * r * .55 + [0, 0, .55], c + o * r + [0, 0, -.25]
        for up in (1, -1):
            d.poly("leaf", [c, m + w, e, m - w], (0, 0, up))


# ---- Below the shell -------------------------------------------------------------------------------------------------
def below(d):
    """Platforms, promenades, the two mall floors and the floor of the garden, on both sides of the road."""
    west, east = GAP
    for ring in DECKS:
        d.slab("bronze", ring, -.28, QUAY, True, "bronze")
        d.slab("dark", s.Polygon(ring).buffer(-1.1, join_style="mitre").exterior.coords[:-1], DEEP, -.28, False)
    # Fenders at the water line round both ends, and piles along the sides.
    for t in (d, Draw(d.m, True)):
        for v in np.linspace(-LEDGE + .15, LEDGE - .15, 33):
            t.box("bronze", .02, .3, v - .11, v + .11, WATER - 2.5, -.28, (0, 1, 3))
        for z in (-1, 1):
            for u in np.arange(1.2, 17 if z < 0 else 23.5, 1.15):
                t.box("bronze", u - .15, u + .15, *sorted((z * (LEDGE - .3), z * (LEDGE - .02))), WATER - 2.5, -.28, (0, 1, 4 if z < 0 else 2))
        t.box("bronze", -.08, .02, -LEDGE, LEDGE, WATER + .15, WATER + .45)
        rocks(t)
    for u in np.arange(38, west, 7.945):
        d.box("bronze", u - .5, u + .5, -19.3, -18.2, DEEP, -.28, (0, 1))
        d.box("bronze", u - .5, u + .5, 16.4, 17.4, DEEP, -.28, (0, 1))
    # The mall: ground floor and upper floor, with one passage through each.
    P0, P1 = PASSAGE
    ground = [(13.2, 45.6), (50.0, west), (east, 268.5)]
    for a, b in ground:
        d.box("dark", a, b, -13.6, 13.6, 0, 3.8, (0,))
    d.box("dark", 13.2, west, -13.8, 13.8, 3.8, UPPER)
    d.box("dark", east, 268.5, -13.8, 13.8, 3.8, UPPER)
    for a, b in ((13.2, P0), (P1, west), (east, 268.5)):
        d.box("dark", a, b, -13.4, 13.4, UPPER, SOFFIT, (0, 1))
    for z in (-1, 1):                                   # thresholds between the passage and the two foot bridges
        d.box("bronze", P0, P1, *((-14.3, -13.8) if z < 0 else (13.8, 17.4)), UPPER - .5, UPPER)
    # The floor of the garden, with a pale edge.
    for a, b in ((13.0, west - 4), (west - 4, east + 4), (east + 4, LENGTH - 13.0)):
        d.box("bronze", a, b, -15.6, 15.6, SOFFIT, GARDEN - .2, (1, 3, 5) if a > 20 and b < 260 else (1, 3) if a < 20 else (1, 5))
        d.poly("dark", [(a, -15.6, GARDEN - .2), (b, -15.6, GARDEN - .2), (b, 15.6, GARDEN - .2), (a, 15.6, GARDEN - .2)], (0, 0, 1))
    low0, low1 = TIP + PITCH * LOW_END, LENGTH - TIP - PITCH * LOW_END
    for z in (-1, 1):
        side = lambda k: sorted((z * 13.6, z * k))
        for a, b in ((14.5, 44), (51.5, west - 1), (east + 1, 246), (251, 267)):
            n = max(1, round((b - a) / 3.97))
            for k in range(n + 1):
                u = a + (b - a) * k / n
                if low0 < u < low1:                     # piers in front of the shops
                    d.box("bronze", u - .32, u + .32, *side(14.6), 0, 4.0, (0, 1, 4 if z < 0 else 2))
                elif k % 2 == 0:                        # round columns under the shell
                    c = [(u + .42 * np.cos(q), z * 14.5 + .42 * np.sin(q)) for q in np.arange(8) * np.pi / 4]
                    walls(d, "bronze", c, 0, 3.7)
                if k < n:
                    d.poly("glass", [(u + .5, z * 13.68, .5), (u + (b - a) / n - .5, z * 13.68, .5), (u + (b - a) / n - .5, z * 13.68, 3.4), (u + .5, z * 13.68, 3.4)], (0, z, 0))
        for a, b in ((low0 + .5, west), (east, low1 - .5)):
            d.box("steel", a, b, *side(14.8), 3.9, UPPER + .5)      # fascia over the shops
            n = max(1, round((b - a) / PITCH))
            for k in range(n):
                u0, u1 = a + (b - a) * (k + .06) / n, a + (b - a) * (k + .94) / n
                d.poly("glass", [(u0, z * 13.46, UPPER + 1), (u1, z * 13.46, UPPER + 1), (u1, z * 13.46, 10.2), (u0, z * 13.46, 10.2)], (0, z, 0))
        for a, b in ((11.8, low0), (low1, LENGTH - 11.8)):          # soffit between the shell's foot and the wall
            for q0, q1 in (((a, P0), (P1, b)) if a < 100 else ((a, b),)):
                d.box("steel", q0, q1, *sorted((z * 13.8, z * 16.4)), 3.6, 3.8)
        for u in (low0, low1):                                      # the shell's lower rows end in an upright edge
            q = HALF[:3]
            for i in range(2):
                d.hexa("steel", [(u - .35, z * (q[i][0] - 1.1), q[i][1]), (u + .35, z * (q[i][0] - 1.1), q[i][1]), (u + .35, z * (q[i][0] + .1), q[i][1]), (u - .35, z * (q[i][0] + .1), q[i][1]),
                                 (u - .35, z * (q[i + 1][0] - 1.1), q[i + 1][1]), (u + .35, z * (q[i + 1][0] - 1.1), q[i + 1][1]), (u + .35, z * (q[i + 1][0] + .1), q[i + 1][1]), (u - .35, z * (q[i + 1][0] + .1), q[i + 1][1])])
    # Railings along the water, open where a bridge or a square meets the platform.
    e = LEDGE - .15
    rail(d, [(24, e), (.15, e), (.15, -e), (17.2, -e)], 0, 1.95)
    rail(d, [(29.2, 17.45), (west - .2, 17.45)], 0, 3.2)
    rail(d, [(34.5, -19.35), (138.6, -19.35)], 0, 3.2); rail(d, [(142.6, -19.35), (west - .2, -19.35)], 0, 3.2)
    rail(d, [(253.2, -e), (LENGTH - .15, -e), (LENGTH - .15, e), (LENGTH - 24, e)], 0, 1.95)
    rail(d, [(LENGTH - 24, 17.45), (east + .2, 17.45)], 0, 3.2)


def rocks(d):
    """The green stones at the foot of the fenders."""
    n = 12
    v = np.linspace(-LEDGE - .3, LEDGE + .3, n + 1)
    reach = 1.1 + .4 * np.sin(np.arange(n + 1) * 2.3)
    for i in range(n):
        d.poly("leaf", [(0, v[i], WATER + .1), (0, v[i + 1], WATER + .1), (-reach[i + 1], v[i + 1], WATER - .3), (-reach[i], v[i], WATER - .3)], (-1, 0, 1))


def garden(d):
    """The planted beds, the path between them and the trees one sees through the openings."""
    a, b = 48.5, LENGTH - 48.5
    u = np.linspace(a, b, 25)
    path = -5 + 2.2 * np.sin((u - a) / 26)
    y0, y1 = GARDEN - .2, GARDEN + .35
    for low, high in ((lambda k: -14.6, lambda k: path[k] - 2), (lambda k: path[k] + 2, lambda k: 14.6)):
        ring = [(u[k], low(k)) for k in range(25)] + [(u[k], high(k)) for k in range(24, -1, -1)]
        d.slab("dark", ring, y0, y1, False, "leaf")
    rng = np.random.default_rng(4)
    for k in range(74):
        x = a + 2 + (b - a - 4) * (k + rng.uniform(0, .8)) / 74
        side = -1 if k % 3 == 0 else 1
        q = np.interp(x, u, path) + side * rng.uniform(3.6, 7 if side < 0 else 16)
        q = np.clip(q, -13.2, 13.2)
        kind = k % 4
        if kind == 1:
            fern(d, x, q, y1, rng.uniform(2.2, 4.0), rng.uniform(1.7, 2.3))
        elif kind == 3 and abs(q) < 10:
            h = rng.uniform(2.5, 4)
            d.box("dark", x - .12, x + .12, q - .12, q + .12, y1, y1 + h, (0, 1))
            bush(d, x, q, y1 + h + .6, 1.7, 1.15)
        else:
            bush(d, x, q, y1 + .6, rng.uniform(.9, 1.6), .9)


def full():
    m = Model(MATERIALS)
    d, t = Draw(m), Draw(m, True)
    lattice(d); lattice_nodes(d)
    hoop(d); hoop(t)
    end(d, "bronze"); end(t, "bronze")
    below(d); garden(d)
    return m


# ---- The simple file -------------------------------------------------------------------------------------------------
def far():
    # Colours are the mean of what the full file shows there.
    m = Model({"film": (0xB1B6B9, .1, .55), "timber": (0xBBA993, 0, .75), "steel": (0x989DA0, .15, .55), "bronze": (0xA4998D, .1, .65),
               "dark": (0x625E5A, .1, .7), "hoop": (0xCCCBC5, 0, .8), "mixed": (0x827A70, 0, .75), "leaf": (0x465A33, 0, .9)})
    d = Draw(m)
    f, t = rim()
    # The section, with an extra point between the levels near the ridge so that the tip stays round.
    steps = [0, 1, 2, 3, 4, 5, 5.5, 6, 6.4, 6.75, 7]
    steps += [14 - q for q in steps[-2::-1]]
    edge = f(np.interp(steps, range(15), t))
    outer = edge[:, 1:]
    n = np.array([[np.interp(q, range(15), [normal(l)[k] for l in range(15)]) for k in (0, 1)] for q in steps])
    inner = outer - n / np.linalg.norm(n, axis=1)[:, None] * .8
    tip = edge[:, 0] - 1.2                                            # the tube stands out from the edge

    def strip(k, a, b, name="film", ends=(True, True), free=(False, False)):
        """One long plate of the shell between section points k and k + 1. a and b are its ends at either point."""
        (a0, a1), (b0, b1) = a, b
        o0, o1, i0, i1 = outer[k], outer[k + 1], inner[k], inner[k + 1]
        up = np.array([0, *(n[k] + n[k + 1])])
        d.poly(name, [(a0, *o0), (b0, *o0), (b1, *o1), (a1, *o1)], up)
        # The inside, with the colour of the sky seen through the hoops at either end.
        x0, x1 = max(a0, CLEAR), min(b0, LENGTH - CLEAR)
        y0, y1 = max(a1, CLEAR), min(b1, LENGTH - CLEAR)
        for name_, p0, p1, q0, q1 in (("hoop", a0, a1, x0, y0), ("timber", x0, y0, x1, y1), ("hoop", x1, y1, b0, b1)):
            if q0 - p0 > .01 or q1 - p1 > .01:
                d.poly(name_, [(p0, *i0), (q0, *i0), (q1, *i1), (p1, *i1)], -up)
        if ends[0]:
            d.poly("steel", [(a0, *o0), (a1, *o1), (a1, *i1), (a0, *i0)], (-1, 0, 0))
        if ends[1]:
            d.poly("steel", [(b0, *o0), (b1, *o1), (b1, *i1), (b0, *i0)], (1, 0, 0))
        side = np.array([0, *(outer[k + 1] - outer[k])])
        if free[0]:
            d.poly("steel", [(a0, *o0), (b0, *o0), (b0, *i0), (a0, *i0)], -side)
        if free[1]:
            d.poly("steel", [(a1, *o1), (b1, *o1), (b1, *i1), (a1, *i1)], side)

    low = TIP + PITCH * LOW_END, LENGTH - TIP - PITCH * LOW_END
    vents = TIP + PITCH * 3.5, TIP + PITCH * 9.5
    hole = TIP + PITCH * 10.5, TIP + PITCH * 29.5
    for k in range(len(steps) - 1):
        q = min(steps[k], 14 - steps[k + 1])                          # rows up from the foot
        west, east = (tip[k], tip[k + 1]), (LENGTH - tip[k], LENGTH - tip[k + 1])
        same = lambda u: (u, u)
        south = steps[k] < TOP
        if q < 2:
            foot = (q == 0 and south, q == 0 and not south)
            for a, b in ((west, same(PASSAGE[0])), (same(PASSAGE[1]), same(low[0])), (same(low[1]), east)):
                strip(k, a, b, free=foot)
        elif q == 2:
            free = (south, not south)
            u = [west, same(vents[0]), same(vents[1]), same(LENGTH - vents[1]), same(LENGTH - vents[0]), east]
            for i in range(5):
                strip(k, u[i], u[i + 1], "mixed" if i in (1, 3) else "film", (i == 0, i == 4), free)
        elif 6 <= steps[k] and steps[k + 1] <= 9:                     # the opening over the garden
            strip(k, west, same(hole[0])); strip(k, same(hole[1]), east)
        else:
            strip(k, west, east, free=(steps[k] == 9, steps[k + 1] == 6))
    for (low_, g), (high, h) in white_beams():
        a, b = node(low_, g), node(high, h)
        o = out_at(low_) + out_at(high)
        d.bar("steel", a, b, .55, .9, o, 0, ())
    simple_base(d)
    return m


def white_beams():
    """The members that cross the opening over the garden, as pairs of nodes."""
    for tri, row, up, mid in triangles():
        if row not in (6, 7, 8) or not up or not HOLE[0] < mid < HOLE[1]:
            continue
        for foot in tri[:2]:
            pair = foot, tri[2]
            ends = [k for k in pair if k[0] in (6, 8)]
            if crossing(*ends[0]) and HOLE[0] < min(foot[1], tri[2][1]) + .3 and max(foot[1], tri[2][1]) - .3 < HOLE[1]:
                yield pair


RIM = .13 / SURVEY


def simple_base(d):
    west, east = GAP
    P0, P1 = PASSAGE
    for ring in DECKS:
        d.slab("mixed", ring, DEEP, QUAY, True, "bronze")
        # The viewer ends a wall .1 m below its top. Without this rim people get in below the deck where the ground is .5 to .6 m lower.
        walls(d, "mixed", ring, QUAY, QUAY + RIM)
    for a, b in ((13.2, 45.6), (50.0, west), (east, 268.5)):
        d.box("mixed", a, b, -14, 14, 0, 3.8)
    d.box("mixed", 13.2, west, -14, 14, 3.8, UPPER)
    d.box("mixed", east, 268.5, -14, 14, 3.8, UPPER)
    for z in (-1, 1):
        d.box("bronze", P0, P1, *((-14.3, -14) if z < 0 else (14, 17.4)), UPPER - .5, UPPER)
    for a, b in ((13.2, P0), (P1, west), (east, 268.5)):
        d.box("dark", a, b, -13.6, 13.6, UPPER, SOFFIT)
    d.box("bronze", 13.2, LENGTH - 13.2, -15.6, 15.6, SOFFIT, GARDEN)
    d.box("leaf", 48.5, LENGTH - 48.5, -14.6, 14.6, GARDEN, GARDEN + .5)
    for t in (d, Draw(d.m, True)):
        fu, fv, _ = FOOT; ku, kv, ky = KNEE; lu, lv, ly = LIP; tu, ty = LANDING
        # The base as three closed blocks: the stairs, and the leaning blocks below and above the knee.
        t.hexa("mixed", [(fu, -INNER, 0), (9, -INNER, 0), (9, INNER, 0), (fu, INNER, 0), (tu, -INNER, ty), (9, -INNER, ty), (9, INNER, ty), (tu, INNER, ty)])
        t.hexa("dark", [(9, -INNER, 0), (13.2, -INNER, 0), (13.2, INNER, 0), (9, INNER, 0), (9, -INNER, ty), (13.2, -INNER, ty), (13.2, INNER, ty), (9, INNER, ty)])
        t.hexa("dark", [(9, -INNER, ty), (13.2, -INNER, ty), (13.2, INNER, ty), (9, INNER, ty), (4.6, -INNER, ly), (13.2, -INNER, ly), (13.2, INNER, ly), (4.6, INNER, ly)])
        for z in (-1, 1):
            i = z * INNER
            t.hexa("mixed", [(fu, i, 0), (13.2, i, 0), (13.2, z * fv, 0), (fu, z * fv, 0), (ku, i, ky), (13.2, i, ky), (13.2, z * kv, ky), (ku, z * kv, ky)])
            t.hexa("bronze", [(ku, i, ky), (13.2, i, ky), (13.2, z * kv, ky), (ku, z * kv, ky), (lu, i, ly), (13.2, i, ly), (13.2, z * 15.4, ly), (lu, z * lv, ly)])
        t.slab("bronze", [(lu, -lv), (lu, lv), (8.2, 15.0), (13.2, 15.4), (13.2, -15.4), (8.2, -15.0)], ly, GARDEN + .2)
        t.slab("dark", rounded(9.2, 46, -11.6, 11.6, 2.5, 1), GARDEN, 17.2)
        t.slab("dark", rounded(10.6, 45, -7.6, 7.6, 2.2, 1), 17.2, 21.3)


def smooth(path, name, normals):
    """Give the cushions their normals. The kit writes flat faces only. Faces of the same material that come after the
    cushions stay flat."""
    raw = Path(path).read_bytes()
    size = int.from_bytes(raw[12:16], "little")
    doc, blob = json.loads(raw[20:20 + size]), raw[28 + size:]
    part = doc["meshes"][0]["primitives"][[m["name"] for m in doc["materials"]].index(name)]
    corner = doc["accessors"][part["indices"]]
    start = doc["bufferViews"][corner["bufferView"]]["byteOffset"]
    index = np.frombuffer(blob, {5123: "<u2", 5125: "<u4"}[corner["componentType"]], corner["count"], start)
    place_ = doc["accessors"][part["attributes"]["POSITION"]]
    points = np.frombuffer(blob, "<f4", place_["count"] * 3, doc["bufferViews"][place_["bufferView"]]["byteOffset"]).reshape(-1, 3)
    normals = np.concatenate(normals)
    flat = points[index][len(normals):].reshape(-1, 3, 3)
    flat = np.cross(flat[:, 1] - flat[:, 0], flat[:, 2] - flat[:, 0])
    normals = np.vstack([normals, np.repeat(flat / np.linalg.norm(flat, axis=1)[:, None], 3, axis=0)])
    both, index = np.unique(np.hstack([points[index], normals.astype("<f4").round(3)]), axis=0, return_inverse=True)
    index = index.reshape(-1).astype("<u2")
    # Write every array again, so that nothing unused stays in the file.
    arrays = []
    for a in doc["accessors"]:
        v = doc["bufferViews"][a["bufferView"]]
        arrays.append(blob[v["byteOffset"]:v["byteOffset"] + v["byteLength"]])
    arrays[part["attributes"]["POSITION"]], arrays[part["indices"]] = both[:, :3].tobytes(), index.tobytes()
    place_["count"], corner["componentType"] = len(both), 5123
    part["attributes"]["NORMAL"] = len(arrays)
    arrays.append(both[:, 3:].tobytes())
    doc["accessors"].append({"bufferView": len(doc["bufferViews"]), "componentType": 5126, "count": len(both), "type": "VEC3"})
    doc["bufferViews"].append({"buffer": 0, "target": 34962})
    blob = b""
    for v, a in zip(doc["bufferViews"], arrays):
        v["byteOffset"], v["byteLength"] = len(blob), len(a)
        blob += a + b"\0" * (-len(a) % 4)
    doc["buffers"][0]["byteLength"] = len(blob)
    text = json.dumps(doc, separators=(",", ":")).encode(); text += b" " * (-len(text) % 4)
    Path(path).write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A)
                           + text + struct.pack("<II", len(blob), 0x004E4942) + blob)


if __name__ == "__main__":
    here = Path(__file__).with_suffix("")
    full().save(f"{here}.glb")
    for name, normals in CUSHIONS.items():
        smooth(f"{here}.glb", name, normals)
    far().save(f"{here}-far.glb")
