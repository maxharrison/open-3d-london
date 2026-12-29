"""The Mansion House, the home of the Lord Mayor of London, by George Dance the Elder.

OSM way/33695114 v22, EA 1 m LiDAR and the photos in models.geojson. x runs along the front to the east and y to the north,
from the middle of the front of the portico, so the building lies at negative y. z is above sea level. All in metres.
The heights of the front come from a photo whose camera was fitted to OSM and the survey, and so do the windows of the west
side. No photo shows the east side beyond its first bays or the south side. They repeat the west side, without its porch."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

HERE = Path(__file__).resolve().parent
LEVEL = 13.0                                # where the map puts y = 0
MIDDLE = np.array([9.532, 30.300])       # the origin, east and north of E532670 N181070
TURN = np.radians(-18.15)                   # the way of x
DEPTH = 10.0                                # the foot of all walls. The lowest pavement is 12.0 m.

# Heights.
LEDGE = 16.6                                # the top of the basement of large stones, and the floor of the portico
STRING, STRING_TOP = 22.2, 22.75            # the moulding with small blocks between the two rows of windows
CAP, CAPS = 25.95, 27.3                     # the capitals
CORNICE = 29.1
ATTIC, RAIL = 33.0, 34.2                    # the storey above the cornice, and its balustrade
APEX = 32.95                                # the top of the pediment
MAIN, UPPER = (17.6, 20.15), (23.6, 26.1)   # the two rows of windows

HALF, NORTH, SOUTH = 15.0, -4.2, -65.45     # the walls
AXES = [3.13 * k for k in range(-4, 5)]     # the nine windows of the front

MATERIALS = {
    "stone": (0xC8BEAB, 0, .95),
    "stone:pale": (0xDAD2C3, 0, .9),        # the cleaner stone of the attic, and the white windows
    "stone:dark": (0x80776A, 0, .95),
    "leaded": (0x30363C, .1, .4),           # windows. The glass of the map would show rooms behind them.
    "lead": (0x74777A, .1, .75),
    "blue": (0x3A62A8, .1, .6),             # gates and window bars
    "gold": (0xA9812F, .7, .35),
    "wood": (0x46301F, 0, .7),
}


def spot(x, y):
    """From the axes of the building to east and north."""
    c, t = np.cos(TURN), np.sin(TURN)
    return MIDDLE + np.array([x * c - y * t, x * t + y * c])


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


def plan(*corners):
    return s.Polygon([spot(*p) for p in corners])


def brick(m, name, x0, x1, y0, y1, z0, z1, top=None):
    solid(m, name, plan((x0, y0), (x1, y0), (x1, y1), (x0, y1)), z0, z1, top)


# Parts of the walls.
def sash(f, holes, c, z, half=.64, blind=False):
    """A window with white bars, or a blank one."""
    p = s.box(c - half, z[0], c + half, z[1])
    holes.append(p)
    if blind:
        f.reveal("stone", p, -.22)
        f.plate("stone", p, -.22)
    else:
        glazed(f, "stone", p, .28, 0, 3, 4, "leaded", "stone:pale", .07)
        for x in (p.bounds[0], p.bounds[2] - .09):
            f.plate("stone:pale", s.box(x, z[0], x + .09, z[1]), -.22)
    frame(f, "stone", p, .2, 0, .1)


def hood(f, c, arc, half=1.0, z=20.75):
    """A small pediment over a window, with a garland below it."""
    f.pediment("stone", c - half, c + half, z + .14, .55, 0, .42, arc=arc)
    f.garland("stone", c - .55, c + .55, z - .12, .14, .02, .11, 5)
    for q in (-1, 1):
        f.box("stone", c + q * (half - .12) - .1, c + q * (half - .12) + .1, z - .45, z + .02, 0, .25, (1, 4))


def low_window(f, holes, c, half, top, foot, kind="window"):
    """An opening of the basement with a round head."""
    p = arch(c, half, foot, top, 9) if kind != "back door" else s.box(c - half, foot, c + half, top)
    holes.append(p)
    f.reveal("stone", p, -.35)
    f.plate({"window": "leaded", "blank": "stone", "door": "wood", "back door": "wood"}[kind], p, -.35)
    if kind == "window":                    # blue iron bars
        for k in range(1, 4):
            x = c - half + k * half / 2
            f.plate("blue", s.box(x - .05, foot, x + .05, top).intersection(p), -.12)
        for z in (foot + .35, top - half):
            f.plate("blue", s.box(c - half, z - .05, c + half, z + .05), -.12)
        f.relief("blue", p.difference(p.buffer(-.1)), -.12, -.12, "none")


def basement(f, a, b, holes, d=0., top=LEDGE, name="stone"):
    """Large stones with deep joints from the ground to the ledge, leaving out the openings and their arches."""
    gaps = sorted((p.bounds[0], p.bounds[2]) for p in holes)
    x = a
    for lo, hi in [*[(p - .32, q + .32) for p, q in gaps], (b, b)]:
        courses(f, name, x, max(x, lo), DEPTH, top - .42, d, .52, .07)
        x = max(x, hi)
    for p in holes:
        x0, z0, x1, z1 = p.bounds
        f.plate(name, s.box(x0 - .32, DEPTH, x1 + .32, top - .42).difference(p), d)
        if z0 > DEPTH:
            f.box(name, x0 - .15, x1 + .15, z0 - .2, z0, d, d + .1)
        f.box(name, (x0 + x1) / 2 - .2, (x0 + x1) / 2 + .2, z1, top - .42, d, d + .12, (1, 4))
    f.sweep(name, [(d, top - .42), (d + .12, top - .36), (d + .12, top)], a, b, False)


def string(f, a, b, d=0.):
    """The moulding with blocks between the rows of windows."""
    f.sweep("stone", [(d, STRING - .1), (d + .08, STRING - .05), (d + .08, STRING + .3), (d + .32, STRING + .34), (d + .32, STRING_TOP), (d, STRING_TOP + .05)], a, b, False)
    n = max(1, round((b - a) / .42))
    for k in range(n):
        c = a + (k + .5) * (b - a) / n
        f.box("stone", c - .11, c + .11, STRING - .02, STRING + .3, d + .08, d + .26, (1, 4))


def giant(f, c, wide=1.0):
    """A flat Corinthian column as high as two storeys."""
    f.box("stone", c - wide / 2 - .18, c + wide / 2 + .18, LEDGE, LEDGE + .28, 0, .42, (0, 4))
    f.box("stone", c - wide / 2 - .1, c + wide / 2 + .1, LEDGE + .28, LEDGE + .55, 0, .33, (0, 4))
    f.pilaster("stone", c - wide / 2, c + wide / 2, LEDGE + .5, CAPS, .2, None, "corinthian", CAPS - CAP)
    for x in (-.42, .42):                   # the curls at its corners
        f.bump("stone", c + x * wide, CAPS - .42, .2, .3, .16, 6)


def attic_window(f, holes, c, blind=False):
    p = s.box(c - .56, 30.45, c + .56, 31.6)
    holes.append(p)
    if blind:
        f.reveal("stone:pale", p, -.18)
        f.plate("stone:pale", p, -.18)
    else:
        glazed(f, "stone:pale", p, .22, 0, 3, 2, "leaded", "stone:pale", .07)
    frame(f, "stone:pale", p, .17, 0, .08)


ENTABLATURE = [(0, CAPS), (.05, 27.4), (.05, 27.75), (.14, 27.8), (.1, 27.85), (.1, 28.3), (.3, 28.42), (.3, 28.62), (.85, 28.72), (.95, CORNICE), (-.6, CORNICE + .04)]


def brackets(f, a, b, d=0., pitch=.66):
    """The blocks below the edge of the cornice, and the finer ones under them."""
    n = max(1, round((b - a) / pitch))
    for k in range(n):
        c = a + (k + .5) * (b - a) / n
        f.box("stone", c - .14, c + .14, 28.44, 28.7, d + .3, d + .78, (1, 4))


RETURN = .6                                 # how far the cornice of a short side goes round its corners


def corner(m, x, y, inward):
    """The cornice of the front or the back, with its two corners. inward is the way into the building."""
    line = [spot(x, y + inward * RETURN), spot(x, y), spot(-x, y), spot(-x, y + inward * RETURN)]
    band(m, "stone", line, ENTABLATURE)


# The sides.
def side(m, east):
    """One of the two long sides. Everything counts from the north, and the east side is the mirror of the west."""
    a, b = spot(-HALF, NORTH), spot(-HALF, SOUTH)
    if east:
        a, b = spot(HALF, SOUTH), spot(HALF, NORTH)
    f = Face(m, a, b)
    at_ = (lambda y: y - SOUTH) if east else (lambda y: NORTH - y)
    span = lambda y0, y1: tuple(sorted((at_(y0), at_(y1))))
    holes, low, set_back = [], [], []
    # Flat columns of the two end parts.
    for y in (-4.8, -6.7, -11.05, -12.75, -17.65, -19.75, -53.6, -55.7, -60.7, -62.6, -64.85):
        giant(f, at_(y), 1.05)
    # The bays with a niche or a blank window.
    for y, niche in ((-8.9, True), (-50.7, False)):
        c = at_(y)
        if niche:
            sash(f, holes, c, UPPER, .62, True)
            p = arch(c, .62, 17.65, 20.45, 9)
            holes.append(p)
            f.reveal("stone", p, -.55)
            f.plate("stone:dark", p, -.55)
            f.relief("stone", arch(c, .86, 19.7, 20.7, 9).difference(arch(c, .62, 19, 20.45, 9)), 0, .12)
            for q in (-1, 1):
                f.box("stone", c + q * .74 - .12, c + q * .74 + .12, 17.65, 19.7, 0, .08, (0, 4))
                f.box("stone", c + q * .76 - .18, c + q * .76 + .18, 19.6, 19.82, 0, .18, (4,))
            f.box("stone", c - .7, c + .7, 21.0, 21.8, 0, .05, (4,))
            f.box("stone", c - 1.2, c + 1.2, 17.4, 17.62, 0, .16, (4,))
        else:
            for z, half in ((UPPER, .62), ((17.5, 20.2), .72)):
                p = s.box(c - half, z[0], c + half, z[1])
                set_back.append(p)
                f.reveal("stone", p, -.55, -.35)
                f.plate("stone:dark", p, -.55)
                frame(f, "stone", p, .2, -.35, .1)
            f.pediment("stone", c - 1.05, c + 1.05, 20.9, .55, -.35, .1)
    # The two great windows with round heads, which break the cornice.
    for y in (-15.2, -58.2):
        c = at_(y)
        p = arch(c, 1.45, 22.95, 30.9, 13)
        holes.append(p)
        f.reveal("stone", p.intersection(s.box(-99, 0, 999, CAPS)), -.4)
        f.plate("leaded", p, -.4)
        for x in (-.9, -.3, .3, .9):
            f.plate("stone:pale", s.box(c + x - .04, 22.95, c + x + .04, 31).intersection(p), -.35)
        for z in np.arange(23.75, 30.8, .8):
            f.plate("stone:pale", s.box(c - 1.45, z - .04, c + 1.45, z + .04).intersection(p), -.35)
        f.relief("stone", arch(c, 1.8, CAPS, 31.25, 13).difference(p), -.66, .14)
        sash(f, holes, c, (17.6, 20.0), .75)
        hood(f, c, True, 1.1)
        for q in (-1, 1):
            f.box("stone", c + q * 1.62 - .17, c + q * 1.62 + .17, 22.95, CAPS, 0, .14, (0, 4))
    # The middle, with seven windows.
    for k, y in enumerate((-23.76, -27.86, -31.26, -34.66, -38.06, -41.46, -45.56)):
        sash(f, holes, at_(y), UPPER)
        sash(f, holes, at_(y), MAIN)
        hood(f, at_(y), k % 2 == 0)
    # The basement.
    ground = 13.5 if east else 12.5
    for y, half, top, foot, kind in ((-9.05, .6, 15.55, 14.1, "window"), (-15.2, 1.0, 15.6, 13.7, "window"), (-23.8, .6, 15.3, 13.9, "window"), (-27.4, .5, 15.3, 13.9, "window"),
                                     (-31.26, .7, 15.4, DEPTH, "door"), (-34.4, .55, 15.3, 13.9, "window"), (-37.55, .55, 15.3, 13.9, "window"),
                                     (-41.5, .75, 15.45, DEPTH, "door"), (-45.35, .7, 15.4, 13.6, "blank"), (-50.4, .55, 14.95, DEPTH, "back door"), (-58.2, 1.0, 15.6, 13.7, "window")):
        if east and "door" in kind and y != -41.5:
            foot, kind = ground + .9, "window"
        low_window(f, low, at_(y), half, top, foot, kind)
    basement(f, 0, f.size, low)
    lo, hi = span(-48.35, -52.95)           # this bay lies back
    back = s.box(lo, LEDGE, hi, CAPS)
    wall = s.box(0, LEDGE, f.size, CAPS).difference(s.union_all(holes))
    f.plate("stone", wall.difference(back))
    f.reveal("stone", back, -.35)
    f.plate("stone", back.difference(s.union_all(set_back)), -.35)
    ends = [0, *sorted(at_(y) for y in (-4.8, -6.7, -11.05, -12.75, -17.65, -19.75, -53.6, -55.7, -60.7, -62.6, -64.85)), f.size]
    great = [span(-15.2 - 1.8, -15.2 + 1.8), span(-58.2 - 1.8, -58.2 + 1.8)]
    for x0, x1 in zip(ends, ends[1:]):
        x0, x1 = x0 + (.53 if x0 else 0), x1 - (.53 if x1 < f.size else 0)
        if x1 - x0 < .3:
            continue
        hit = [g for g in great if x0 < sum(g) / 2 < x1]
        if x0 < sum(span(-48.35, -52.95)) / 2 < x1:
            string(f, *span(-48.35, -52.95), -.35)
            string(f, *((x0, lo) if abs(x0 - lo) > abs(x1 - hi) else (hi, x1)))
            continue
        string(f, x0, x1) if not hit else [string(f, *q) for q in ((x0, hit[0][0]), (hit[0][1], x1)) if q[1] - q[0] > .2]
    west, last = span(-20.95, -48.35)         # the corner stones of the middle part, which stands out a little
    for e, w in ((west, 1), (last, -1)):
        x0, x1 = sorted((e, e + w * .9))
        f.box("stone", x0, x1, LEDGE, CAPS, 0, .1, (0, 1, 4))
    edges = [RETURN, *[q for g in sorted(great) for q in g], f.size - RETURN]
    for x0, x1 in zip(edges[::2], edges[1::2]):
        f.sweep("stone", ENTABLATURE, x0, x1)
        brackets(f, x0, x1)
    return f


def attic(m):
    """The storey above the cornice, with piers, a balustrade in front and over the long sides, and closed parapets."""
    h, y0, y1 = 14.35, -4.95, SOUTH + .65
    faces = [((h, y0), (-h, y0)), ((-h, y0), (-h, y1)), ((-h, y1), (h, y1)), ((h, y1), (h, y0))]
    for k, (a, b) in enumerate(faces):
        f = Face(m, spot(*a), spot(*b))
        size = f.size
        if k % 2:
            pos = (lambda y: y0 - y) if k == 1 else (lambda y: y - y1)
            wins = [(pos(y), y in (-8.9, -50.7)) for y in (-8.9, -23.76, -27.86, -31.26, -34.66, -38.06, -41.46, -45.56, -50.7)]
            piers = [pos(y) for y in (-6.6, -11.05, -12.75, -17.65, -19.75, -53.6, -55.7, -60.7, -62.6)]
        else:
            wins = [(h - x, False) for x in AXES] if k == 0 else [(h + x, False) for x in AXES]
            piers = [h - x for x in (-11.05, -7.8, -4.68, 4.68, 7.8, 11.05)]
        holes = []
        for c, blind in wins:
            attic_window(f, holes, c, blind)
        f.plate("stone:pale", s.box(0, CORNICE, size, ATTIC).difference(s.union_all(holes)))
        f.sweep("stone:pale", [(0, ATTIC - .1), (.1, ATTIC - .05), (.3, ATTIC + .08), (.3, ATTIC + .22), (-.45, ATTIC + .25)], -.0, size, False)
        for c in [.45, *piers, size - .45]:
            f.box("stone:pale", c - .42, c + .42, CORNICE, ATTIC - .1, 0, .14, (0, 1, 4))
        if k % 2:                           # closed walls at the ends and balusters over the middle
            lo, hi = sorted((pos(-20.6), pos(-48.4)))
            for x0, x1 in ((0, lo), (hi, size)):
                f.box("stone:pale", x0, x1, ATTIC + .2, RAIL - .15, -.4, -.05, (0, 1, 3, 5))
                f.box("stone:pale", x0, x1, RAIL - .15, RAIL, -.45, .02, (3, 5))
            balustrade(f, "stone:pale", lo, hi, ATTIC + .2, RAIL, -.22, 3.45, .7)
            for y in (-15.2, -58.2):        # the higher parapet over a great window
                c = pos(y)
                f.box("stone:pale", c - 4.6, c + 4.6, ATTIC + .2, RAIL + .55, -.5, .06, (0,))
        else:
            balustrade(f, "stone:pale", 0, size, ATTIC + .2, RAIL, -.22, 3.2, .7)
    return h, y0, y1


def roofs(m, far=False):
    """Two low roofs with a flat part between them and an open court, all from the survey."""
    h, y0, y1 = 13.95, -5.35, SOUTH + 1.05
    if far:
        h, y0, y1 = 14.35, -4.95, SOUTH + .65
    court = plan((-5.5, -40.5), (6, -40.5), (6, -28), (-5.5, -28))
    flat(m, "lead", plan((-h, y0), (h, y0), (h, y1), (-h, y1)).difference(court), ATTIC + .15)
    for north, south, ridge in ((-10.2, -20.4, 37.0), (-46.4, -63.4, 37.2)):
        mid, eave = (north + south) / 2, 34.6
        a, b = [(-13, south), (13, south), (13, north), (-13, north)], [(-10, mid), (10, mid)]
        brick(m, "stone:pale", -13, 13, south, north, ATTIC, eave)
        p = [at(*spot(*q), eave) for q in a]
        r = [at(*spot(*q), ridge) for q in b]
        for t in ((p[0], p[1], r[1]), (p[0], r[1], r[0]), (p[2], p[3], r[0]), (p[2], r[0], r[1]), (p[3], p[0], r[0]), (p[1], p[2], r[1])):
            m.add("lead", [t])
    for x0, x1, a, b, z in ((-13, -6.6, -41.5, -20.4, 36.2), (7.4, 13, -41.5, -25, 37.3), (-6.6, 7.4, -27.2, -20.4, 36.0), (-6.6, 7.4, -46.4, -41.2, 36.2)):
        brick(m, "stone:pale", x0, x1, a, b, ATTIC, z, "lead")
    for x0, x1, a, b, z in ((-12.8, -10.2, -26.6, -24.6, 38.6), (-7.4, -3.2, -28.2, -25.4, 38.4), (4.4, 7.6, -29.2, -24.8, 39.0), (9.6, 12.2, -35.6, -33.6, 38.8), (-11.6, -9.4, -42.6, -40.8, 38.6),
                            (3.4, 5.6, -46.6, -45, 38.0)):
        brick(m, "stone:pale", x0, x1, a, b, ATTIC, z, "lead")    # chimneys and machine rooms
    ring = [spot(*q) for q in ((-5.5, -28), (6, -28), (6, -40.5), (-5.5, -40.5))]
    band(m, "stone:pale", ring, [(0, 26.4), (0, 36.0)], True)
    flat(m, "lead", court, 26.4)
    if not far:
        brick(m, "leaded", -4, 4.5, -38.5, -30, 26.4, 27.2)


def front(m):
    f = Face(m, spot(HALF, NORTH), spot(-HALF, NORTH))
    at_ = lambda x: HALF - x
    holes = []
    for k, x in enumerate(AXES):
        sash(f, holes, at_(x), UPPER)
        if k != 4:
            sash(f, holes, at_(x), MAIN)
            hood(f, at_(x), k % 2 == 0)
    door = s.box(HALF - .86, LEDGE, HALF + .86, 19.8)
    holes.append(door)
    f.reveal("stone", door, -.4)
    f.plate("wood", door, -.4)
    for x in (-.45, .45):
        for z in (17.0, 17.75, 18.5, 19.2):
            f.box("wood", HALF + x - .28, HALF + x + .28, z, z + .5, -.4, -.33, (4,))
    frame(f, "stone", door, .24, 0, .12, False)
    f.box("stone", HALF - 1.25, HALF + 1.25, 20.0, 20.25, 0, .45, (4,))
    f.box("stone", HALF - .85, HALF + .85, 20.5, 21.6, 0, .1, (4,))
    f.plate("stone", s.box(0, LEDGE, f.size, CAPS).difference(s.union_all(holes)))
    edges = [0]
    for x in (14.4, 11.0, 7.8, 4.68, 1.56, -1.56, -4.68, -7.8, -11.0, -14.4):
        wide = 1.15 if abs(x) > 14 else .98
        giant(f, at_(x), wide)
        edges += [at_(x) - wide / 2, at_(x) + wide / 2]
    edges.append(f.size)
    for x0, x1 in zip(edges[::2], edges[1::2]):
        if x1 - x0 > .3:
            string(f, x0, x1)
    low = []
    for x in (12.6, -12.6):
        low_window(f, low, at_(x), .6, 15.4, 14.0)
    basement(f, 0, f.size, low)
    corner(m, HALF, NORTH, -1)
    brackets(f, 0, at_(9.3))
    brackets(f, at_(-9.3), f.size)


def stage(m, far=False):
    """The high base of the portico, with the stairs at its two ends behind blue gates."""
    f = Face(m, spot(9.05, 0), spot(-9.05, 0))
    c = f.size / 2
    if not far:
        low = []
        for x in (-6.45, -3.25, 3.25, 6.45):
            low_window(f, low, c + x, .67, 15.45, 13.9)
        low_window(f, low, c, .68, 15.5, DEPTH, "door")
        basement(f, 0, f.size, low)
    for a, b in (((9.05, NORTH), (9.05, 0)), ((-9.05, 0), (-9.05, NORTH))):
        Face(m, spot(*a), spot(*b)).plate("stone", s.box(0, DEPTH, -NORTH, LEDGE))
    top = .12
    flat(m, "stone", plan((9.05, NORTH), (9.05, top), (-9.05, top), (-9.05, NORTH)), LEDGE)
    for q in (-1, 1):
        P = lambda x, y: spot(q * x, y)
        order = lambda ring: s.Polygon([P(*p) for p in ring])
        # The way from the lamp to the corner of the building, where the gate stands.
        line = lambda x: -.35 + (NORTH + .35) * (x - 11.6) / (HALF - 11.6)
        steps = 18
        for k in range(0, steps, 1):
            x0, x1 = 13.95 - 4.9 * k / steps, 13.95 - 4.9 * (k + 1) / steps
            z = 13.2 + (LEDGE - 13.2) * (k + 1) / steps
            y = -.45 if x0 < 11.6 else line(x0) - .15
            quad(m, "stone", at(*P(x0, NORTH), z), at(*P(x0, y), z), at(*P(x1, y), z), at(*P(x1, NORTH), z), [0, 0, 1])
            quad(m, "stone", at(*P(x0, NORTH), z - .19 if k else DEPTH), at(*P(x0, y), z - .19 if k else DEPTH), at(*P(x0, y), z), at(*P(x0, NORTH), z), [*(P(1, 0) - P(0, 0)), 0])
        # The wall beside the stair, with a sloping balustrade.
        rise = lambda x: LEDGE - .1 + (14.95 - LEDGE) * (x - 9.05) / (11.3 - 9.05)
        ring = [(9.05, DEPTH), (11.3, DEPTH), (11.3, rise(11.3)), (9.05, rise(9.05))]
        for y, look in ((0, 1), (-.45, -1)):
            quad(m, "stone", *[at(*P(x, y), z) for x, z in ring], [*((P(0, 1) - P(0, 0)) * look), 0])
        quad(m, "stone", at(*P(9.05, 0), rise(9.05)), at(*P(11.3, 0), rise(11.3)), at(*P(11.3, -.45), rise(11.3)), at(*P(9.05, -.45), rise(9.05)), [0, 0, 1])
        m.beam("stone", at(*P(9.0, -.22), rise(9.05) + .85), at(*P(11.4, -.22), rise(11.3) + .85), .34, .16, [0, 1, 0])
        for k in range(7):
            x = 9.25 + k * .31
            turned(m, "stone", *P(x, -.22), [(.07, rise(x)), (.12, rise(x) + .28), (.06, rise(x) + .8)], 5)
        # The pier with a golden lamp.
        solid(m, "stone", order([(11.3, -.6), (11.95, -.6), (11.95, .08), (11.3, .08)]), DEPTH, 15.45)
        solid(m, "stone", order([(11.2, -.7), (12.05, -.7), (12.05, .18), (11.2, .18)]), 15.45, 15.68)
        x, y = P(11.62, -.26)
        turned(m, "gold", x, y, [(.24, 15.68), (.24, 15.8), (.1, 15.95), (.16, 16.2), (.09, 16.45)], 6)
        turned(m, "leaded", x, y, [(.2, 16.45), (.3, 17.05)], 6)
        turned(m, "gold", x, y, [(.34, 17.05), (.34, 17.12), (.16, 17.32), (.05, 17.4), (.08, 17.5), (0, 17.62)], 6)
        # The gate.
        a, b = P(11.95, line(11.95)), P(HALF, NORTH)
        g = Face(m, *((b, a) if q > 0 else (a, b)))
        for z in (13.75, 14.95, 15.25):
            g.box("blue", 0, g.size, z, z + .1, -.05, .05, (3, 5))
        n = round(g.size / .46)
        for k in range(n + 1):
            x = min(max(k * g.size / n, .05), g.size - .05)
            tall = k % 4 == 0
            g.box("blue", x - .05, x + .05, 13.0, 15.75 if tall else 15.4, -.05, .05, (0,))
            if tall:
                turned(m, "blue", *g.spot(x, 0), [(.05, 15.75), (.13, 15.9), (0, 16.15)], 4)


def portico(m):
    """Six columns that carry a pediment with carved figures."""
    f = Face(m, spot(8.65, -.75), spot(-8.65, -.75))
    c = f.size / 2
    for x in (-7.8, -4.68, -1.56, 1.56, 4.68, 7.8):
        column(m, "stone", f.spot(c + x, -.62), f.way, LEDGE, CAPS, .575, True, 16)
        for t in range(8):                  # the leaves of the capital
            a = t * np.pi / 4
            for z, r in ((CAP + .3, .56), (CAP + .72, .62)):
                p = f.spot(c + x, -.62) + r * np.array([np.cos(a + z), np.sin(a + z)])
                turned(m, "stone", *p, [(.02, z - .22), (.13, z), (0, z + .14)], 4, a + z)
    u = [spot(8.65, NORTH), spot(8.65, -.75), spot(-8.65, -.75), spot(-8.65, NORTH)]
    edge = [p for p in ENTABLATURE[:-1]]
    band(m, "stone", u, [*edge, (.2, CORNICE + .02)])
    flat(m, "stone", plan((8.65, NORTH), (8.65, -.75), (-8.65, -.75), (-8.65, NORTH)), CAPS, False)
    for k in range(5):                      # deep panels in the ceiling
        x = (k - 2) * 3.12
        flat(m, "stone:dark", plan((x + 1.1, NORTH + .5), (x + 1.1, -2.1), (x - 1.1, -2.1), (x - 1.1, NORTH + .5)), CAPS - .02, False)
    brackets(f, 0, f.size)
    for a, b in ((u[0], u[1]), (u[2], u[3])):
        g = Face(m, a, b)
        brackets(g, 0, g.size)
    # The pediment.
    half, foot = 9.45, CORNICE + .02
    f.plate("stone", s.Polygon([(c - half + .6, foot), (c + half - .6, foot), (c, APEX - .3)]), 0)
    slope = (APEX - foot - .28) / half
    lower = s.Polygon([(c - half, foot), (c, APEX - .66), (c + half, foot), (c + half, foot + .28), (c, APEX), (c - half, foot + .28)])
    f.relief("stone", lower, 0, .95)
    for q in (-1, 1):                       # its sloping blocks and roof
        for k in range(11):
            x = q * (half - 1.1 - k * .78)
            z = APEX - .9 - abs(x) * slope
            f.box("stone", c + x - .17, c + x + .17, z - .02, z + .32, 0, .75, (4,))
        quad(m, "lead", f.at(c, APEX, 0), f.at(c + q * half, foot + .28, 0), f.at(c + q * half, foot + .28, -4.3), f.at(c, APEX, -4.3), [*(f.step * q * .3), 1])
    f.box("stone", c - .55, c + .55, APEX - .25, APEX + .16, .1, .95, (0,))
    # The carved figures: London in the middle, with people on both sides that lie down towards the corners.
    people = [(0, 2.75, .5), (-1.0, 2.1, .46), (1.05, 2.2, .46), (-1.95, 1.75, .46), (2.0, 1.75, .46), (-2.95, 1.45, .46), (2.95, 1.45, .44), (-3.9, 1.1, .44), (3.9, 1.15, .42),
              (-4.85, .82, .4), (4.8, .85, .4), (-5.8, .55, .36), (5.7, .6, .36), (-6.7, .36, .3), (6.6, .4, .3)]
    for k, (x, high, r) in enumerate(people):
        e = -1 if k % 2 else 1
        f.bump("stone", c + x, foot + high * .28, r * 1.15, 0, .5, 7)
        f.bump("stone", c + x + .1 * e, foot + high * .6, r * .9, 0, .55, 7)
        f.bump("stone", c + x + .16 * e, foot + high * .9, r * .45, .12, .4, 6)
        f.beam("stone", (c + x - r * e, foot + high * .72), (c + x + r * 1.4 * e, foot + high * .4), .17, .25, .4)
        f.beam("stone", (c + x, foot + high * .3), (c + x - r * 1.6 * e, foot + .12), .2, .25, .35)
    f.medallion("stone", c - .5, foot + 1.0, .45, .25, .4)


def walbrook(m, far=False):
    """The porch on the west side, and the canopy along the pavement."""
    x0, x1, mid, half = -18.1, -HALF, -31.26, 2.75
    solid(m, "stone", plan((x0 + .3, mid - half + .3), (x1, mid - half + .3), (x1, mid + half - .3), (x0 + .3, mid + half - .3)), 16.0, 16.5)
    solid(m, "stone", plan((x0, mid - half), (x1, mid - half), (x1, mid + half), (x0, mid + half)), 16.5, 17.0)
    for z, e in ((16.0, .3), (16.5, 0)):
        flat(m, "stone", plan((x0 + e, mid - half + e), (x1, mid - half + e), (x1, mid + half - e), (x0 + e, mid + half - e)), z, False)
    for y in (mid - 1.9, mid + 1.9):
        if far:
            turned(m, "stone", *spot(-17.35, y), [(.36, DEPTH), (.32, 16.0)], 5)
        else:
            f = Face(m, spot(-17.35, y), spot(-17.35, y - 1))
            brick(m, "stone", -17.8, -16.9, y - .45, y + .45, DEPTH, 12.75)
            f.column("stone", 0, 12.75, 16.0, .33, 0, "ionic", False, 12)
            f2 = Face(m, spot(-HALF, y + .35), spot(-HALF, y - .35))
            f2.box("stone", 0, .7, DEPTH, 16.0, 0, .25, (0, 1, 4))
    brick(m, "lead", -17.5, -HALF, -28.4, -4.6, 16.12, 16.24)
    flat(m, "lead", plan((-17.5, -28.4), (-HALF, -28.4), (-HALF, -4.6), (-17.5, -4.6)), 16.12, False)
    if not far:
        for y in np.arange(-6.4, -28, -3.6):
            m.beam("stone:dark", at(*spot(-17.4, y), 16.3), at(*spot(-HALF, y), 17.9), .1, .1, [0, 1, 0])


def south(m):
    """The back, which no photo shows: windows in the same rows, on a plain wall."""
    f = Face(m, spot(-HALF, SOUTH), spot(HALF, SOUTH))
    holes, low = [], []
    for x in AXES:
        sash(f, holes, HALF + x, UPPER)
        sash(f, holes, HALF + x, MAIN)
    f.plate("stone", s.box(0, LEDGE, f.size, CAPS).difference(s.union_all(holes)))
    basement(f, 0, f.size, low)
    string(f, 0, f.size)
    corner(m, -HALF, SOUTH, 1)
    brackets(f, 0, f.size)


def pole(m, sides=8):
    turned(m, "stone:pale", *spot(0, -7.5), [(.3, 33.1), (.14, 33.6), (.07, 45.6), (.17, 45.7), (0, 46.0)], sides)


def full():
    m = Model(MATERIALS)
    front(m)
    stage(m)
    portico(m)
    side(m, False)
    side(m, True)
    south(m)
    attic(m)
    roofs(m)
    walbrook(m)
    pole(m)
    return m


def far():
    m = Model(MATERIALS)
    corners = [spot(HALF, NORTH), spot(-HALF, NORTH), spot(-HALF, SOUTH), spot(HALF, SOUTH)]
    band(m, "stone", corners, [(0, DEPTH), (.12, LEDGE), (0, LEDGE), (0, CAPS), (.12, 28.4), (.9, 28.75), (.95, CORNICE), (-.65, CORNICE)], True)
    inner = [spot(*p) for p in ((14.35, -4.95), (-14.35, -4.95), (-14.35, SOUTH + .65), (14.35, SOUTH + .65))]
    band(m, "stone:pale", inner, [(0, CORNICE), (0, RAIL), (-.45, RAIL), (-.45, ATTIC + .15)], True)
    roofs(m, True)
    walls = [((HALF, NORTH), (-HALF, NORTH)), ((-HALF, NORTH), (-HALF, SOUTH)), ((-HALF, SOUTH), (HALF, SOUTH)), ((HALF, SOUTH), (HALF, NORTH))]
    ys = (-23.76, -27.86, -31.26, -34.66, -38.06, -41.46, -45.56)
    for k, (a, b) in enumerate(walls):
        f = Face(m, spot(*a), spot(*b))
        cs = [HALF + x for x in AXES] if k % 2 == 0 else [NORTH - y if k == 1 else y - SOUTH for y in ys]
        for c in cs:
            for z0, z1 in (MAIN, UPPER):
                if not (k == 0 and z0 < 20 and abs(c - HALF) < .1):
                    f.plate("leaded", s.box(c - .64, z0, c + .64, z1), .1)
            f.plate("leaded", s.box(c - .5, 30.45, c + .5, 31.6), -.55)
        if k % 2:
            for y in (-15.2, -58.2):
                c = NORTH - y if k == 1 else y - SOUTH
                f.plate("leaded", s.box(c - 1.45, 22.95, c + 1.45, CAPS), .1)
                f.box("stone:pale", c - 4.6, c + 4.6, RAIL, RAIL + .55, -1.15, -.59, (0,))
            for y in (-4.8, -6.7, -11.05, -12.75, -17.65, -19.75, -53.6, -55.7, -60.7, -62.6, -64.85):
                c = NORTH - y if k == 1 else y - SOUTH
                f.box("stone", c - .5, c + .5, LEDGE, CAPS, 0, .22, (0, 1, 4))
        elif k == 0:
            for x in (14.4, 11.0, 7.8, 4.68, 1.56, -1.56, -4.68, -7.8, -11.0, -14.4):
                f.box("stone", HALF - x - .5, HALF - x + .5, LEDGE, CAPS, 0, .22, (0, 1, 4))
            f.plate("wood", s.box(HALF - .86, LEDGE, HALF + .86, 19.8), .1)
    # The portico and its base.
    stage_ = plan((9.05, NORTH), (9.05, 0), (-9.05, 0), (-9.05, NORTH))
    solid(m, "stone", stage_, DEPTH, LEDGE)
    f = Face(m, spot(9.05, 0), spot(-9.05, 0))
    for x in (-6.45, -3.25, 0, 3.25, 6.45):
        f.plate("leaded", s.box(9.05 + x - .6, 13.9, 9.05 + x + .6, 15.4), .1)
    for x in (-7.8, -4.68, -1.56, 1.56, 4.68, 7.8):
        turned(m, "stone", *spot(x, -1.37), [(.72, LEDGE), (.56, LEDGE + .7), (.5, CAP), (.78, CAPS)], 6)
    u = [spot(8.65, NORTH), spot(8.65, -.75), spot(-8.65, -.75), spot(-8.65, NORTH)]
    band(m, "stone", u, [(0, CAPS), (.12, 28.4), (.9, 28.75), (.95, CORNICE)])
    flat(m, "stone", s.Polygon(u), CAPS, False)
    y = .2
    p, q, r = (at(*spot(9.6, y), CORNICE), at(*spot(-9.6, y), CORNICE), at(*spot(0, y), APEX))
    m.add("stone", [[p, q, r]])
    p1, q1, r1 = (at(*spot(9.6, -5.2), CORNICE), at(*spot(-9.6, -5.2), CORNICE), at(*spot(0, -5.2), APEX))
    m.add("lead", [[p, r, r1], [p, r1, p1], [r, q, q1], [r, q1, r1]])
    # The stairs are shut in reality, so the gates are a wall here and nobody gets behind them.
    for e in (-1, 1):
        P = lambda x, y: spot(e * x, y)
        solid(m, "stone", s.Polygon([P(9.05, NORTH), P(9.05, 0), P(11.95, 0), P(11.95, -.7), P(HALF, NORTH)]), DEPTH, 13.6)
        solid(m, "stone", s.Polygon([P(9.05, -.45), P(9.05, 0), P(11.95, 0), P(11.95, -.45)]), DEPTH, 15.7)
        quad(m, "stone", at(*P(13.95, NORTH), 13.6), at(*P(13.2, -2.4), 13.6), at(*P(9.05, -.45), LEDGE), at(*P(9.05, NORTH), LEDGE), [0, 0, 1])
        g = s.LineString([P(11.95, -.75), P(HALF, NORTH)]).buffer(.06, cap_style="flat")
        solid(m, "blue", g, DEPTH, 15.4)
        turned(m, "gold", *P(11.62, -.26), [(.25, 15.7), (.3, 17.0), (0, 17.6)], 4)
    walbrook(m, True)
    pole(m, 4)
    return m


if __name__ == "__main__":
    for make, file in ((full, "mansion-house.glb"), (far, "mansion-house-far.glb")):
        make().save(HERE / file)
