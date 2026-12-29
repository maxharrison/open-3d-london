"""Shared by the two models of the Bank of England: axes, heights, colours, and helpers for walls, columns, balustrades
and windows.

x runs east and y north from a point in the middle of the block. z is above sea level. All in metres. The building of
Herbert Baker and the front on Threadneedle Street are turned by 26.2 degrees. turned_by() goes from their axes to x and y."""

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 13.0                                # where the map puts y = 0
MIDDLE = 532730.0, 181200.0
DEPTH = 10.0                                # the foot of all walls. The lowest pavement is 12.0 m.
AXIS = 7.24                                 # the middle of the front on Threadneedle Street, in the turned axes

# Heights of the outer wall, from the survey and from photos whose cameras were fitted to OSM.
PLINTH, CAPS, FRIEZE, CORNICE, RAIL = 14.6, 21.55, 21.9, 22.9, 24.6
LOW = 21.7                                  # the low roofs behind the wall
# Heights of the building behind it.
BAND, WALL_TOP, LEDGE, TOP_RAIL, ATTIC, RIDGE = 30.7, 38.1, 39.1, 40.35, 42.6, 48.7

MATERIALS = {
    "stone": (0xDAD0BE, 0, .9),             # the pale stone of the upper building
    "stone:worn": (0xC8BFAE, 0, .95),       # the greyer stone of the outer wall
    "stone:dark": (0x8A8376, 0, .95),       # weathered tops, joints and the shade in recesses
    "leaded": (0x272D33, .1, .4),           # windows. The glass of the map would show rooms behind them.
    "tiles": (0x373836, 0, .8),             # the dark pantiles
    "lead": (0x7A7C7A, .1, .75),            # flat roofs and machine rooms
    "copper": (0x93AC90, .1, .7),
    "metal": (0x35322E, .2, .5),           # bronze doors
    "gold": (0xB98A25, .7, .35),
}


def model(*names):
    return Model({n: MATERIALS[n] for n in names})


def turned_by(x, y):
    return np.array([x * .89726 - y * .44151, x * .44151 + y * .89726])


# Plain shapes.
def at(x, y, z):
    return np.array([x, z - LEVEL, -y])


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way, in x, y and z."""
    look = np.array([look[0], look[2], -look[1]])
    f = np.array([[a, b, c], [a, c, d]])
    f = f[np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1) > 1e-6]
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def flat(m, name, shape, z, up=True):
    """A face of any outline in x and y. z is a number or a function of x and y."""
    high = z if callable(z) else lambda x, y: z
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > 1e-3:
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
                m.add(name, [at(*p, high(*p)) for p in (c if up else c[::-1])])


def offset(line, d, closed=False):
    """The line moved out to its right by d, with mitred corners."""
    p = np.asarray(line, float)
    ahead = np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0)
    ahead /= np.linalg.norm(ahead, axis=1)[:, None]
    n = np.stack([ahead[:, 1], -ahead[:, 0]], 1)
    before = np.vstack([n[-1:], n[:-1]]) if closed else np.vstack([n[:1], n])
    after = n if closed else np.vstack([n, n[-1:]])
    return p + d * (before + after) / np.maximum(1 + (before * after).sum(1), .3)[:, None]


def strips(m, name, rows, gaps=()):
    for low, high in zip(rows, rows[1:]):
        t = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
        if len(gaps):
            t = t[~np.isin(np.arange(len(t)) % (len(low) - 1), gaps)]
        m.add(name, t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6])


def band(m, name, line, profile, closed=False, gaps=()):
    """Run a moulding along a line. profile lists (out, z) from the bottom, and the outside is on the right. gaps has the
    numbers of the stretches that stay free."""
    rows = []
    for d, z in profile:
        p = offset(line, d, closed)
        rows.append(np.array([at(*q, z) for q in (np.vstack([p, p[:1]]) if closed else p)]))
    strips(m, name, rows, gaps)


def turned(m, name, x, y, rings, sides=8, start=0., part=1., star=1.):
    """Turn a profile of (radius, z) about an upright axis. part is the share of a full turn. star makes every second
    corner that much nearer to the axis."""
    turn = start + np.arange(sides + 1) * 2 * np.pi * part / sides
    k = np.where(np.arange(sides + 1) % 2, star, 1)
    strips(m, name, [np.stack([x + r * k * np.cos(turn), np.full(sides + 1, z - LEVEL), -y - r * k * np.sin(turn)], 1) for r, z in rings])


def block(m, name, spot, way, wide, deep, z0, z1, skip=(0,), top=0):
    """A box that is turned: way looks out from its middle."""
    c, w = np.asarray(spot, float), np.asarray(way, float) / np.linalg.norm(way)
    n = np.array([-w[1], w[0]])
    m.hexa(name, [at(*(c + w * p * (deep / 2 + e) + n * q * (wide / 2 + e)), z) for z, e in ((z0, 0), (z1, top))
                  for p, q in ((-1, 1), (-1, -1), (1, -1), (1, 1))], skip)


def solid(m, name, shape, z0, z1, top=None):
    """An upright block of any outline, without its underside."""
    for p in s.get_parts(shape):
        p = s.geometry.polygon.orient(p)
        for ring in (p.exterior, *p.interiors):
            band(m, name, np.asarray(ring.coords)[:-1], [(0, z0), (0, z1)], True)
        flat(m, top or name, p, z1)


def path(shape):
    """The corners of the outside of a shape, anticlockwise, so that the outside is on the right."""
    return np.asarray(s.geometry.polygon.orient(shape).exterior.coords)[:-1]


def rounded(before, corner, after, r, n=6):
    """The points of a round corner between two straight lines."""
    p, a, b = (np.asarray(q, float) for q in (corner, before, after))
    u, v = (a - p) / np.linalg.norm(a - p), (b - p) / np.linalg.norm(b - p)
    half = np.arccos(np.clip(u @ v, -1, 1)) / 2
    mid = p + (u + v) / np.linalg.norm(u + v) * r / np.sin(half)
    p0, p1 = p + u * r / np.tan(half) - mid, p + v * r / np.tan(half) - mid
    a0, a1 = np.arctan2(p0[1], p0[0]), np.arctan2(p1[1], p1[0])
    turn = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi
    return [mid + r * np.array([np.cos(a0 + turn * k / n), np.sin(a0 + turn * k / n)]) for k in range(n + 1)]


class Face(Front):
    """A wall between two points that has the outside on its right. It counts from the first point, and h is z."""
    def __init__(self, m, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        self.start, self.size = a, np.linalg.norm(b - a)
        self.step = (b - a) / self.size
        self.way = np.array([self.step[1], -self.step[0]])
        super().__init__(m, a, a + self.step, a + np.array([-self.step[1], self.step[0]]))

    def at(self, a, h, d):
        return super().at(a, h - LEVEL, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [0, LEVEL], d)

    def spot(self, a, d):
        return self.start + self.step * a + self.way * d

    def plate(self, name, shape, d=0.):
        """A flat face without sides."""
        self.relief(name, shape, d, d, "none")

    def floor(self, name, s0, s1, d0, d1, z, up=True):
        flat(self.m, name, s.Polygon([self.spot(*p) for p in ((s0, d0), (s1, d0), (s1, d1), (s0, d1))]), z, up)


# Parts of walls.
def courses(f, name, s0, s1, z0, z1, d=0., high=.55, deep=.06):
    """A wall of stones with a groove along each joint."""
    if s1 - s0 < .02:
        return
    n = max(1, round((z1 - z0) / high))
    p = [(d, z0)]
    for k in range(1, n):
        z = z0 + (z1 - z0) * k / n
        p += [(d, z - .05), (d - deep, z), (d, z + .05)]
    f.sweep(name, [*p, (d, z1)], s0, s1, False)


def arch(c, half, z0, z1, steps=7):
    """An opening with a round head whose top is at z1."""
    return Front.opening(Unit, c, half, z0, z1, True, steps)


class Unit:
    unit = 1


def glazed(f, wall, shape, deep=.3, d=0., cols=2, rows=3, back="leaded", bars="stone", bar=.1):
    """Close an opening with a window. The bars are flat."""
    x0, z0, x1, z1 = shape.bounds
    f.reveal(wall, shape, d - deep, d)
    f.plate(back, shape, d - deep)
    for k in range(1, cols):
        x = x0 + (x1 - x0) * k / cols
        f.plate(bars, s.box(x - bar / 2, z0, x + bar / 2, z1).intersection(shape), d - deep + .05)
    for k in range(1, rows):
        z = z0 + (z1 - z0) * k / rows
        f.plate(bars, s.box(x0, z - bar / 2, x1, z + bar / 2).intersection(shape), d - deep + .05)


def frame(f, name, shape, wide=.2, d0=0., out=.09, sill=True, sides="all"):
    """A raised frame round an opening."""
    x0, z0, x1, z1 = shape.bounds
    ring = shape.buffer(wide, join_style="mitre").difference(shape).intersection(s.box(x0 - 9, z0, x1 + 9, 999))
    f.relief(name, ring, d0, d0 + out, sides)
    if sill:
        f.box(name, x0 - wide * 1.4, x1 + wide * 1.4, z0 - .18, z0, d0, d0 + out + .1)


def pilaster(f, name, c, z0=PLINTH, z1=CAPS, wide=.92, d0=-.22, d1=0., cap=.85):
    """A flat column with leaves at its top."""
    h = wide / 2
    f.box(name, c - h - .08, c + h + .08, z0, z0 + .28, d0, d1 + .08, (0,))
    f.box(name, c - h, c + h, z0 + .28, z1 - cap, d0, d1, (0, 1))
    a, b = z1 - cap, z1 - .14
    f.m.hexa(name, [f.at(c - h, a, d1), f.at(c + h, a, d1), f.at(c + h, a, d0), f.at(c - h, a, d0),
                    f.at(c - h - .14, b, d1 + .16), f.at(c + h + .14, b, d1 + .16), f.at(c + h + .14, b, d0), f.at(c - h - .14, b, d0)], (1, 4))
    f.box(name, c - h - .12, c + h + .12, b, z1, d0, d1 + .12, (1,))


def column(m, name, spot, way, z0, z1, r, flutes=False, sides=10, cap=2.3, simple=False):
    """A Corinthian column. cap is the height of the capital in radii. simple is for one high up."""
    x, y = spot
    a = np.arctan2(way[1], way[0])
    neck = z1 - cap * r
    block(m, name, spot, way, 2.7 * r, 2.7 * r, z0, z0 + .3 * r)
    turned(m, name, x, y, [(1.32 * r, z0 + .3 * r), *([] if simple else [(1.32 * r, z0 + .62 * r)]), (1.05 * r, z0 + .9 * r)], sides, a)
    if simple:
        turned(m, name, x, y, [(r, z0 + .9 * r), (r * .86, neck)], sides, a)
    elif flutes:
        turned(m, name, x, y, [(r * 1.02, z0 + .9 * r), (r * .88, neck)], 20, a, star=.89)
    else:
        turned(m, name, x, y, [(r, z0 + .9 * r), (r * .97, z0 + (neck - z0) * .4), (r * .86, neck)], sides, a)
    h = cap * r
    leaves = ((.86, 0), (1.2, .5), (.98, .52), (1.45, .87)) if simple else ((.86, 0), (1.16, .32), (.92, .34), (1.28, .62), (1., .64), (1.5, .87))
    turned(m, name, x, y, [(p * r, neck + q * h) for p, q in leaves], 8, a, star=.76)
    block(m, name, spot, way, 2.55 * r, 2.55 * r, z1 - .3 * r, z1, ())


def post(m, name, spot, z0, z1, r):
    """A small column, with its foot and its head in one turned shape."""
    turned(m, name, *spot, [(1.35 * r, z0), (1.05 * r, z0 + r), (.85 * r, z1 - 2.2 * r), (1.45 * r, z1)], 4, np.pi / 4)


def balustrade(f, name, s0, s1, z0, z1, d=-.25, bay=4.6, pier=.95, thick=.36, pitch=.5, solids=(), ends=True, blank=False, simple=False):
    """A low wall with balusters between square piers. solids lists the bays that stay closed. simple is for one high up."""
    size = s1 - s0
    n = max(1, round(size / bay))
    base, rail = z0 + .3 * (z1 - z0), z1 - .16 * (z1 - z0)
    f.box(name, s0, s1, z0, base, d - thick / 2, d + thick / 2, (0, 3, 5))
    f.box(name, s0, s1, rail, z1, d - thick / 2 - .05, d + thick / 2 + .05, (3, 5))
    for k in range(n + 1):
        c = s0 + size * k / n
        a, b = max(s0, c - pier / 2), min(s1, c + pier / 2)
        if ends or 0 < k < n:
            f.box(name, a, b, base, z1 + .04, d - thick / 2 - .08, d + thick / 2 + .08, (0,))
    for k in range(n):
        a, b = s0 + size * k / n + pier / 2, s0 + size * (k + 1) / n - pier / 2
        if k in solids or blank or b - a < .5:
            f.box(name, a, b, base, rail, d - thick / 2, d + thick / 2, (0, 1, 3, 5))
            continue
        q = max(1, round((b - a) / pitch))
        for j in range(q):
            c = f.spot(a + (j + .5) * (b - a) / q, d)
            turned(f.m, name, *c, [(.15, base), (.08, rail)] if simple else [(.085, base), (.15, base + .32 * (rail - base)), (.07, rail)], 4, np.arctan2(f.way[1], f.way[0]) + np.pi / 4)


def figure(m, x, y, z, high, way, name="stone", sides=6):
    """A standing statue."""
    a = np.arctan2(way[1], way[0])
    turned(m, name, x, y, [(r * high, z + h * high) for r, h in
                           ((.12, 0), (.085, .22), (.12, .5), (.095, .62), (.15, .77), (.055, .84), (.08, .92), (0, 1))], sides, a)


def urn(m, name, x, y, z, high, simple=False):
    rings = ((.2, 0), (.09, .2), (.27, .65), (0, 1)) if simple else ((.2, 0), (.2, .12), (.09, .2), (.27, .65), (.13, .82), (.18, .92), (0, 1))
    turned(m, name, x, y, [(r * high, z + h * high) for r, h in rings], 5 if simple else 6)


def count(m):
    return sum(len(p) for parts in m.tris.values() for p in parts)
