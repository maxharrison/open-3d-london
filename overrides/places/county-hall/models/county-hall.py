"""County Hall beside the London Eye, by Ralph Knott, 1911 to 1933: a long front of pale stone to the river with a deep
crescent of tall columns between two pavilions, under steep roofs of dark tiles with dormers, chimneys and a copper spire.

p goes along the river front to the south from the middle of the crescent, q inland, z is above sea level, all in metres.
OSM gives the outline, and the survey the roofs, the chimneys and the levels of the terrace and the courts. The windows of the river front and of
the front to Belvedere Road were measured in three photos, whose cameras were fitted to the outline, the ridges and the
chimneys. They agree to about .5 m. No photo shows the north front, so it repeats the others."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 3.57                                # where the map puts y = 0
DEPTH = 0                                   # the foot of all walls. The ground falls to 2.8 m in the north
STONE, WORN, GLASS, SASH, TILE, COPPER, LEAD, IRON = "stone", "worn", "glass", "sash", "tile", "copper", "lead", "iron"
MATERIALS = {STONE: (0xAFAA9E, 0, .85), WORN: (0x888277, 0, .9), GLASS: (0x39424A, .1, .2), SASH: (0xC4C1B8, 0, .7), TILE: (0x3B312D, 0, .95),
             COPPER: (0x6E9084, 0, .8), LEAD: (0x6A6C6C, 0, .8), IRON: (0x24272A, .1, .7)}

BEARING = np.radians(5.744)
U, V = np.array([-np.sin(BEARING), -np.cos(BEARING)]), np.array([np.cos(BEARING), -np.sin(BEARING)])
CORNER = np.array([530611.635 - 530670, 179799.465 - 179793])        # p = 0, q = 0, seen from the origin of the entry

# The floors: the foot and the top of the windows of each, measured on the south wing.
GROUND, FIRST, SECOND, THIRD, FOURTH = (6.95, 9.1), (10.8, 13.7), (15.6, 17.9), (19.35, 21.4), (23, 24.6)
BASE, STRING, CORNICE, PARAPET = 10.45, 14.55, 26.4, 27
FLAT = 35.9                                 # the flat roofs behind the ridges
BAY = 3.73                                  # from window to window
# The roof of tiles, as (metres in from the wall, z). It is flatter at its foot.
ROOF = [(.4, 27.05), (2.6, 30.5), (6.7, 38.1), (8.3, FLAT)]

# The outline with the outside on the right, from the south side of the crescent round to its north side.
LINE = [(26.9, 10), (26.9, -.8), (42.3, -.8), (42.3, 5.4), (112.95, 4.65), (118.08, 82.02), (104.88, 83.66), (104.73, 82.18), (42.1, 90.25), (42.1, 92.68),
        (27.27, 94.55), (27.01, 92.32), (-15.82, 97.79), (-15.56, 100.07), (-30.1, 101.9), (-30.4, 99.3), (-92.26, 107.61), (-92.03, 109.14),
        (-106.24, 110.76), (-113.05, 4.65), (-42.3, 4.69), (-42.3, -.8), (-26.9, -.8), (-26.9, 10)]
# The foot of the long roofs, which run straight behind the pavilions.
EAVES = [(42.3, 5.4), (112.95, 4.65), (117.98, 80.5), (-106.35, 109.5), (-113.05, 4.65), (-42.3, 4.69)]

# The crescent: its middle, the face of the entablature, the columns and the wall behind them.
HUB, FACE, RING, WALL = -5.4, 28, 28.65, 31
STEP, FIRST_COLUMN = 7.29, 5.68             # degrees between the columns, and from the middle to the first
COLUMNS = [q * (FIRST_COLUMN + STEP * k) for q in (-1, 1) for k in range(8)]
TERRACE, PLATFORM, EDGE = 8.4, 10.6, -3.2   # the terrace, the floor of the colonnade, and the front of the terrace
CAPITAL = 23.4                              # the top of all tall columns

# The courts. The passage from Westminster Bridge Road leads to the first at the level of the street there.
COURT = [(73.07, 45.72), (74.09, 66.03), (40.12, 70.36), (37.73, 25), (71.71, 25.65)]
COURT_FLOOR, STREET = 7.5, 7.28
GATE = (115.6, 42.6), (72.9, 45.6)          # the middle of the passage at both ends
GATE_HALF = 2.6
SOUTH_COURTS = [(84, 18.5), (100, 18.5), (98, 37.5), (84.8, 37.5)], [(85.3, 51.5), (99.5, 51.5), (101, 69), (87.5, 70.5)]
SOUTH_LINK = [(84.8, 37.5), (98, 37.5), (99.5, 51.5), (85.3, 51.5)]
MIDDLE = [(22, 40), (12, 40), (12, 36), (-18.5, 36), (-18.5, 60), (-21, 60), (-21, 84), (22.5, 78), (26, 74), (26, 58), (22, 58)]
YARD = [(-20.5, 65), (-3, 65), (-3, 82), (-20.5, 84)]
NORTH_COURT = [(-31.2, 80), (-32.98, 80.12), (-33.37, 78.23), (-50.35, 80.05), (-50.23, 81.26), (-52.65, 81.51), (-52.77, 80), (-56.23, 38), (-57.22, 25.93), (-35.68, 25.78)]
FAR_COURT = [(-66.33, 83.07), (-88.09, 87.91), (-89.47, 70.33), (-94.46, 70.49), (-94.56, 67.95), (-91.5, 67), (-92.8, 46.8), (-95.7, 46), (-96.05, 41.3), (-91, 41.4), (-92.57, 22.02), (-71.56, 22.52), (-70.22, 38), (-66.6, 80)]
# Two wings between the courts that are lower than the rest.
LOW = [(-20.6, 34), (-31, 34), (-31, 84), (-21, 84), (-21, 60), (-20.6, 60)], [(-56.23, 38), (-70.22, 38), (-66.6, 80), (-52.77, 80)]
HALL = (-82, 55.5), 11.2                    # the round hall in the last court

# The chimneys from the survey, as (p, q, half along p, half along q, top).
CHIMNEYS = [(43.3, 9.4, 1.25, 1.9, 45.4), (-43.3, 9.6, 1.25, 1.9, 45.4), *((p, q, 1.05, 1.2, 44.2) for p, q in (
    (78.3, 10.2), (67.3, 10.1), (101, 10), (-98.7, 11.5), (-66.5, 11.3), (-77.4, 11.2), (-105.7, 22), (-104.4, 33.6), (-100.7, 91.8), (107, 24.9), (109.5, 60.8),
    (105.5, 75.7), (77.1, 27.2), (30.5, 40.8), (31.1, 54.8), (79.8, 62.3), (97.7, 77), (79.4, 79.3), (68.4, 80.7), (50.5, 82.9), (19.3, 87.2), (-8.2, 90), (-39.6, 94.8),
    (-58.2, 97.1), (-69.3, 99), (-86.5, 100.7), (-93.1, 102))), (39.5, 85.3, 1.3, 1.8, 44.6), (-28.6, 94, 1.3, 1.8, 44.6)]


def en(a, b):
    return CORNER + a * U + b * V


def at(a, b, z):
    e, n = en(a, b)
    return np.array([e, z - LEVEL, -n])


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def way(a, b, z=0):
    return at(a, b, z) - at(0, 0, 0)


def flat(m, name, shape, z, up=True):
    """A level face of any outline in p and q."""
    for part in s.get_parts(shape):
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
            m.add(name, [at(*p, z) for p in (c if up else c[::-1])])


def box(m, name, s0, s1, v0, v1, z0, z1, skip=(0,)):
    m.hexa(name, [at(a, b, z) for z in (z0, z1) for a, b in ((s0, v0), (s1, v0), (s1, v1), (s0, v1))], skip)


def offset(line, d, closed=False):
    """The line moved out by d, with mitred corners."""
    p = np.asarray(line, float)
    ahead = np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0)
    ahead /= np.linalg.norm(ahead, axis=1)[:, None]
    n = np.stack([ahead[:, 1], -ahead[:, 0]], 1)
    before = np.vstack([n[-1:] if closed else n[:1], n]) if not closed else np.vstack([n[-1:], n[:-1]])
    after = np.vstack([n, n[-1:]]) if not closed else n
    return p + d * (before + after) / (1 + (before * after).sum(1))[:, None]


def band(m, name, line, profile, closed=False):
    """Run a moulding along a line. profile lists (out, z) from the bottom, and the outside is on the right."""
    rows = []
    for d, z in profile:
        p = offset(line, d, closed)
        rows.append(np.array([at(*q, z) for q in (np.vstack([p, p[:1]]) if closed else p)]))
    for low, high in zip(rows, rows[1:]):
        m.add(name, np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)]))


def turned(m, name, a, b, rings, sides, start=0, flutes=False):
    """Turn a profile of (radius, z) about an upright axis."""
    n = sides * (2 if flutes else 1)
    turn = start + np.arange(n + 1) * 2 * np.pi / n
    deep = np.where(np.arange(n + 1) % 2, .9, 1) if flutes else np.ones(n + 1)
    rows = [np.array([at(a + r * k * np.cos(t), b + r * k * np.sin(t), z) for t, k in zip(turn, deep)]) for r, z in rings]
    for low, high in zip(rows, rows[1:]):
        t = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
        m.add(name, t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6])


class Slant(Front):
    """A wall between two points of a line that has the outside on its right. It counts from the first point."""
    def __init__(self, m, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        step = (b - a) / np.linalg.norm(b - a)
        super().__init__(m, en(*a), en(*(a + step)), en(*(a + np.array([-step[1], step[0]]))))
        self.size = np.linalg.norm(b - a)

    def at(self, a, h, d):
        return super().at(a, h - LEVEL, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [0, LEVEL], d)


def round_(angle, r):
    """A point of the crescent. The angle is in degrees from the middle to the south."""
    t = np.radians(angle)
    return r * np.sin(t), HUB + r * np.cos(t)


def arc(r, a0, a1, n):
    return [round_(a, r) for a in np.linspace(a0, a1, n + 1)]


def ribbon(m, name, left, right, look):
    """A strip between two rows of points."""
    for a, b, c, d in zip(left, left[1:], right[1:], right):
        quad(m, name, a, b, c, d, look)


# Windows and walls.
def window(f, a, half, foot, top, d=-.28, cols=2, rows=3):
    """Glass with thin white bars. It returns the hole for the wall."""
    hole = s.box(a - half, foot, a + half, top)
    f.relief(GLASS, hole, d, d, "none")
    for k in range(1, cols):
        x = a - half + 2 * half * k / cols
        f.relief(SASH, s.box(x - .05, foot, x + .05, top), d + .03, d + .03, "none")
    for k in range(1, rows):
        z = foot + (top - foot) * k / rows
        f.relief(SASH, s.box(a - half, z - .05, a + half, z + .05), d + .03, d + .03, "none")
    return hole


def hood(f, a, z):
    """The round hood over a window of the first floor."""
    t = np.linspace(0, np.pi, 5)
    f.relief(STONE, s.Polygon([(a + 1.05 * np.cos(q), z + .95 * np.sin(q)) for q in t]), 0, .24)
    f.box(STONE, a - .3, a + .3, z - .7, z, 0, .3, (1, 4))


def grooves(f, a, b, z0, z1, pitch=.75, gaps=()):
    """The joints of the rusticated stone, as dark lines. gaps are the parts of the wall that have none."""
    for z in np.arange(z0, z1, pitch):
        rest = s.LineString([(a, z), (b, z)])
        for gap in gaps:
            rest = rest.difference(gap)
        for part in s.get_parts(rest):
            if part.length > .2:
                x0, _, x1, _ = part.bounds
                f.relief(WORN, s.box(x0, z - .05, x1, z + .05), .015, .015, "none")


def bays(f, centres, hoods=True):
    """The windows of one bay after the other, and their holes."""
    holes = []
    for a in centres:
        for (foot, top), rows in ((GROUND, 2), (FIRST, 3), (SECOND, 2), (THIRD, 2), (FOURTH, 1)):
            holes.append(window(f, a, .76, foot, top, rows=rows))
        if hoods:
            hood(f, a, 14.35)
        f.box(STONE, a - .95, a + .95, SECOND[0] - .2, SECOND[0], 0, .18, (0, 3, 4, 5))
    return holes


def belts(f, a, b, gap=None):
    """The mouldings along a wall. gap is the middle of a gate, where the lower two stop."""
    for z0, z1, d in ((BASE - .5, BASE, .28), (STRING - .25, STRING, .14), (22.4, 22.65, .16)):
        for x0, x1 in ((a, gap - GATE_HALF), (gap + GATE_HALF, b)) if gap and z1 < 15 else ((a, b),):
            f.box(STONE, x0, x1, z0, z1, 0, d, (4,))


def wing(f, a, b, centres, extra=(), hoods=True, gap=None):
    """A long wall with five rows of windows."""
    holes = bays(f, centres, hoods) + list(extra)
    f.relief(STONE, s.box(a, DEPTH, b, CORNICE).difference(s.union_all(holes)), -.28, 0, "holes")
    belts(f, a, b, gap)
    gaps = [h.buffer(.02) for h in holes]
    grooves(f, a, b, 6.6, 9.8, .8, gaps)


def spread(a, b, n):
    """n places at even steps between a and b, half a step from both ends."""
    return [a + (k + .5) * (b - a) / n for k in range(n)]


def fan(f, a, z, r0, r1, n, d, name=STONE):
    """The long stones round an arch."""
    for k in range(n):
        t0, t1 = np.pi * (k + .1) / n, np.pi * (k + .9) / n
        ring = [(a + r * np.cos(t), z + r * np.sin(t)) for r, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))]
        f.relief(name, s.Polygon(ring), 0, d)


def arched(a, half, foot, spring, crown=None, steps=10):
    """The outline of an opening with a round head."""
    t = np.linspace(0, np.pi, steps + 1)
    rise = half if crown is None else crown - spring
    return s.Polygon([(a - half, foot), (a + half, foot), *((a + half * np.cos(q), spring + rise * np.sin(q)) for q in t)])


def lights(f, a, z0, z1, d, wide=.62, narrow=.42, far=1.63, spandrel=None):
    """Three lights beside each other between stone bars, with a dark panel at the floor between two storeys."""
    for q, half in ((-far, narrow), (0, wide), (far, narrow)):
        window(f, a + q, half, z0, z1, d, 2, 6)
        if spandrel:
            f.relief(IRON, s.box(a + q - half, spandrel[0], a + q + half, spandrel[1]), d + .05, d + .05, "none")


def end(f, a, b, ground=STREET, gate=True):
    """The end of a front: a block of rusticated stone with a tall arch, and a small window in its keystone."""
    c = (a + b) / 2
    niche = arched(c, 1.95, BASE + .05, 19.1)
    key = s.box(c - 1.1, 23.15, c + 1.1, 24.65)
    door = arched(c, 2.3, DEPTH - 1, 7.4, 8.7, 6)
    holes = [niche, key] + ([door] if gate else [])
    f.relief(STONE, s.box(a, DEPTH, b, CORNICE).difference(s.union_all(holes)), -.9, .3, "all")
    # The window in the arch, with a small pediment on brackets halfway.
    f.relief(WORN, niche, -.9, -.9, "none")
    for q, half in ((-1.2, .32), (0, .6), (1.2, .32)):
        for z0, z1 in ((10.7, 13.6), (15.9, 20.3 if q == 0 else 19.6)):
            f.relief(GLASS, s.box(c + q - half, z0, c + q + half, z1), -.87, -.87, "none")
        f.relief(IRON, s.box(c + q - half, 17.6, c + q + half, 18.5), -.84, -.84, "none")
    f.box(STONE, c - 1.3, c + 1.3, 14.2, 14.5, -.9, -.2)
    f.pediment(STONE, c - 1.3, c + 1.3, 14.6, .7, -.9, -.2)
    f.relief(GLASS, key, -.3, -.3, "none")
    for x in (-.37, .37):
        f.relief(STONE, s.box(c + x - .07, 23.15, c + x + .07, 24.65), -.25, -.25, "none")
    if gate:
        f.relief(IRON, door, -.9, -.9, "none")
        f.relief(GLASS, s.box(c - 1.5, DEPTH, c + 1.5, 7), -.85, -.85, "none")
    # The joints fan out round the arch.
    fan(f, c, 19.1, 2.05, 3.6, 11, .42)
    f.box(STONE, a - .1, b + .1, BASE - .5, BASE, 0, .6, (4,))
    grooves(shifted(f, .3), a, b, 11.2, 24.9, .75, [arched(c, 3.65, 10, 19.1), key.buffer(.15, join_style="mitre")])
    grooves(shifted(f, .3), a, b, 6.6, 9.8, .8, [door.buffer(.3)] if gate else [])


def shifted(f, d):
    """The same wall, moved out by d."""
    g = object.__new__(type(f))
    g.__dict__ = f.__dict__ | {"a": f.a + f.out * d, "b": f.b + f.out * d}
    return g


def ionic(m, a, b, z0, z1, r, facing):
    """A tall plain column with scrolls to the left and the right of its front."""
    box(m, STONE, a - 1.35 * r, a + 1.35 * r, b - 1.35 * r, b + 1.35 * r, z0, z0 + .2)
    turned(m, STONE, a, b, [(1.3 * r, z0 + .2), (1.3 * r, z0 + .42), (1.08 * r, z0 + .55), (r, z0 + .7), (.86 * r, z1 - .75), (1.12 * r, z1 - .45)], 10)
    face = np.asarray(facing, float) / np.hypot(*facing)
    side = np.array([-face[1], face[0]])
    c = np.array([a, b])
    t = np.arange(6) * np.pi / 3
    for q in (-1, 1):
        ring = [(c + side * (q * 1.08 * r + .62 * r * np.cos(k)), z1 - .66 + .62 * r * np.sin(k)) for k in t]
        near, back = ([at(*(p + face * e), z) for p, z in ring] for e in (1.08 * r, -1.08 * r))
        for i in range(6):
            j = (i + 1) % 6
            quad(m, STONE, near[i], near[j], back[j], back[i], (near[i] + near[j]) / 2 - at(*(c + side * q * 1.08 * r + face * 1.08 * r), z1 - .66))
        for k in range(1, 5):
            f = [near[0], near[k], near[k + 1]]
            m.add(STONE, f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), way(*face)) > 0 else f[::-1])
    ring = [c + side * x * 1.4 * r + face * y * 1.2 * r for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.hexa(STONE, [at(*p, z) for z in (z1 - .35, z1) for p in ring])


def urn(m, a, b, z, k=1.):
    turned(m, STONE, a, b, [(1.05 * k, z), (1.05 * k, z + .45 * k), (.85 * k, z + .5 * k), (.8 * k, z + 1 * k), (.45 * k, z + 1.6 * k), (0, z + 2.2 * k)], 7)


def pavilion(m, f, a, b, gate=True):
    """One of the four pavilions: a recess with two tall columns, an arched window in the attic and a gate below."""
    c = (a + b) / 2
    recess = s.box(c - 4.3, 11, c + 4.3, CAPITAL)
    key = arched(c, 1.6, 23.4 + .02, 24.1, 24.7, 6)
    lunette = arched(c, 2.15, 27.05, 27.05)
    arch = arched(c, 2.35, DEPTH - 1, 8.1, 9.55, 8)
    f.relief(STONE, s.box(a, DEPTH, b, 31.6).difference(s.union_all([recess, key, lunette] + ([arch] if gate else []))), -1.7, 0, "all")
    f.relief(STONE, recess, -1.7, -1.7, "none")
    g = shifted(f, -1.7)
    lights(g, c, 15.9, 21.5, .03, .64, .46, 1.72, (18.2, 19.6))
    for q in (-1.72, 1.72):
        g.relief(IRON, s.box(c + q - .4, 11.1, c + q + .4, 14.1), .03, .03, "none")
    g.relief(IRON, s.box(c - .75, 11.1, c + .75, 14.2), .03, .03, "none")
    for q in (-1, 1):
        g.box(STONE, c + q * 1 - .22, c + q * 1 + .22, 11, 14.4, 0, .3, (4,))
    g.pediment(STONE, c - 1.5, c + 1.5, 14.5, 1, 0, .5)
    g.bump(STONE, c, 16.4, .55, .35, .3, 6)
    for name, hole in ((GLASS, key), (GLASS, lunette)):
        f.relief(name, hole, -.45, -.45, "none")
    for x in (-1.3, -.65, 0, .65, 1.3):
        f.relief(SASH, s.box(c + x - .05, 27.05, c + x + .05, 29.3).intersection(lunette), -.41, -.41, "none")
    for x in (-.55, .55):
        f.relief(STONE, s.box(c + x - .08, 23.42, c + x + .08, 24.7).intersection(key), -.41, -.41, "none")
    if gate:
        f.relief(IRON, arch, -1.7, -1.7, "none")
        f.relief(GLASS, s.box(c - 1.7, DEPTH, c + 1.7, 7.4), -1.65, -1.65, "none")
        fan(f, c, 8.1, 2.45, 3.4, 7, .2)
    for q in (-3.2, 3.2):
        spot = f.a + f.along * (c + q) - f.out * .85
        ionic(m, *plan(spot), 11.05, CAPITAL, .58, plan(f.out, True))
    fan(f, c, 27.05, 2.3, 4, 11, .22)
    for q in (-3.5, 3.5):                       # the lions' heads
        f.bump(STONE, c + q, 30.6, .4, 0, .4)
    f.box(STONE, a, b, BASE - .1, 10.95, 0, .3, (4,))
    grooves(f, a, b, 6.6, 10.1, .8, [arch.buffer(1)] if gate else [])
    grooves(f, a, b, 11.6, 24.6, .9, [recess.buffer(.05), key.buffer(.4, join_style="mitre")])


def plan(e, way_only=False):
    """p and q of a point in the plane of the map."""
    e = np.asarray(e, float) - (0 if way_only else CORNER)
    return np.array([e @ U, e @ V])


def side(f, a, b):
    """A short plain wall beside a pavilion."""
    f.relief(STONE, s.box(a, DEPTH, b, 31.6), 0, 0, "none")
    grooves(f, a, b, 11.6, 24.6, .75)


# The parts that all fronts share.
def crown(m):
    """The cornice round the whole outline, with small blocks below it on the river side."""
    profile = [(0, 24.95), (.12, 25), (.12, 25.3), (.5, 25.45), (.5, 25.7), (.8, 25.85), (.8, 26.15), (.9, CORNICE), (.1, CORNICE + .05), (.1, PARAPET), (-.7, PARAPET + .05)]
    band(m, STONE, LINE, profile)
    # The attics of the pavilions.
    for k, box_ in enumerate(ATTICS):
        for i in range(len(box_)):              # the wall of the front has the round window, so nothing covers it
            if not (k < 2 and i == 0 or k == 2 and i == 1 or k == 3 and i == 0):
                a, b = box_[i], box_[(i + 1) % len(box_)]
                quad(m, STONE, at(*a, CORNICE), at(*b, CORNICE), at(*b, 31.4), at(*a, 31.4), way(b[1] - a[1], a[0] - b[0]))
        band(m, STONE, box_, [(0, 31.3), (.4, 31.45), (.4, 31.8), (.1, 31.9), (.1, 32.3), (-.6, 32.35)], True)
        flat(m, LEAD, s.Polygon(offset(box_, -.6, True)), 32.35)


ATTICS = [[(26.9, -.8), (42.3, -.8), (42.3, 11.5), (31, 11.5), (26.9, 6)], [(-42.3, -.8), (-26.9, -.8), (-26.9, 6), (-31, 11.5), (-42.3, 11.5)],
          [(42.1, 90.25 - 5), (42.1, 92.68), (27.27, 94.55), (26.6, 87.2)], [(-15.56, 100.07), (-30.1, 101.9), (-30.9, 94.6), (-16.4, 92.7)]]


def slope(inward):
    return np.interp(inward, *zip(*ROOF))


def tiles(m, line, profile=ROOF, capped=False):
    """A steep roof along a line that has the outside on its right."""
    band(m, TILE, line, [(-a, z) for a, z in profile])
    if capped:
        for i, sign in ((0, -1), (-1, 1)):
            step = np.subtract(line[1], line[0]) if i == 0 else np.subtract(line[-1], line[-2])
            p = [at(*offset(line, -a)[i], z) for a, z in profile]
            low = [at(*offset(line, -a)[i], FLAT - 9) for a in (profile[0][0], profile[-1][0])]
            ring = [low[0], *p, low[1]]
            for k in range(1, len(ring) - 1):
                t = [ring[0], ring[k], ring[k + 1]]
                if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-6:
                    m.add(TILE, t if np.dot(np.cross(t[1] - t[0], t[2] - t[0]), way(*(step * sign))) > 0 else t[::-1])


def dormer(f, a, inward, half, z0, z1, gable=False):
    """A copper window that stands in the roof."""
    back = float(np.interp(z1, [z for _, z in ROOF[:3]], [d for d, _ in ROOF[:3]]))
    d0, d1 = -back, -inward
    f.box(COPPER, a - half, a + half, z0 - .3, z1, d0, d1, (0, 1, 4))
    f.relief(GLASS, s.box(a - half + .22, z0 + .1, a + half - .22, z1 - .2), d1 + .02, d1 + .02, "none")
    f.relief(SASH, s.box(a - .05, z0 + .1, a + .05, z1 - .2), d1 + .04, d1 + .04, "none")
    f.relief(SASH, s.box(a - half + .22, (z0 + z1) / 2 - .1, a + half - .22, (z0 + z1) / 2), d1 + .04, d1 + .04, "none")
    if gable:
        f.gable(COPPER, a - half - .2, a + half + .2, z1, .8, d0 - .5, d1 + .15)
    else:
        f.box(COPPER, a - half - .08, a + half + .08, z1, z1 + .14, d0 - .1, d1 + .06, (0, 4))


def dormers(f, centres, upper):
    for a in centres:
        dormer(f, a, .8, 1, 27.2, 29.45)
    for a in upper:
        dormer(f, a, 2.6, .82, 30.1, 32.1)


def chimney(m, p, q, a, b, top):
    waist = top - 4.4
    box(m, STONE, p - a, p + a, q - b, q + b, 29, waist, (0,))
    box(m, STONE, p - a - .12, p + a + .12, q - b - .12, q + b + .12, waist, waist + .25)
    k = .86
    box(m, STONE, p - k * a, p + k * a, q - k * b, q + k * b, waist + .25, top - .5, (0, 1))
    for z in (2,):                     # the joints between its courses
        box(m, WORN, p - k * a - .02, p + k * a + .02, q - k * b - .02, q + k * b + .02, waist + z, waist + z + .13, (0, 1))
    box(m, STONE, p - a - .08, p + a + .08, q - b - .08, q + b + .08, top - .5, top)


# The crescent.
def crescent(m):
    edge = np.degrees(np.arcsin(26.9 / FACE))
    line = arc(FACE, -edge, edge, 26)
    # Between the columns: a door or a low window, and two storeys above it.
    angles = [-63, *sorted(COLUMNS), 63]
    for a0, a1 in zip(angles, angles[1:]):
        f = Slant(m, round_(a0, WALL), round_(a1, WALL))
        c, size = f.size / 2, f.size
        wall = s.box(0, PLATFORM - .5, size, CAPITAL + .3)
        if a0 == -63 or a1 == 63:
            f.relief(STONE, wall, 0, 0, "none")
        elif a0 == -FIRST_COLUMN:
            door = arched(c, 1.75, PLATFORM, 15.5)
            f.relief(IRON, door, -.6, -.6, "none")
            for x in (-.9, 0, .9):
                f.relief(SASH, s.box(c + x - .05, PLATFORM, c + x + .05, 17.2).intersection(door), -.56, -.56, "none")
            fan(f, c, 15.5, 1.85, 2.6, 9, .2)
            group = s.box(c - 2.1, 19.6, c + 2.1, 22)
            f.relief(STONE, wall.difference(s.union_all([door, group])), -.6, 0, "holes")
            f.relief(STONE, group, -.35, -.35, "none")
            lights(f, c, 19.6, 22, -.32)
            f.bump(STONE, c, 18.6, .6, 0, .4, 6)
        else:
            tall = window(f, c, .76, 16.1, 22, -.3, 3, 7)
            f.relief(IRON, s.box(c - .76, 18.4, c + .76, 19.9), -.24, -.24, "none")
            low = window(f, c, .76, PLATFORM + .1, 14.3, -.4, 2, 2)
            f.relief(STONE, wall.difference(s.union_all([tall, low])), -.4, 0, "holes")
            hood(f, c, 14.85)
        for x in (0, size):                     # a flat pilaster behind each column
            if 0 < a0 + 62 and x == 0 or a1 < 62 and x == size:
                f.box(STONE, *sorted((x, x + (.5 if x == 0 else -.5))), PLATFORM, CAPITAL, 0, .16, (4,))
    for a in COLUMNS:
        ionic(m, *round_(a, RING), PLATFORM, CAPITAL, .62, -np.array(round_(a, 1)) + [0, HUB])
    # The ceiling, the entablature and the attic with its round windows.
    ribbon(m, STONE, [at(*p, CAPITAL) for p in arc(FACE - .02, -64, 64, 34)], [at(*p, CAPITAL) for p in arc(WALL, -64, 64, 34)], way(0, 0, -1))
    band(m, STONE, line, [(0, CAPITAL), (.05, 24.2), (.12, 24.25), (.12, 25), (.5, 25.2), (.5, 25.5), (.9, 25.75), (1, CORNICE), (.1, CORNICE + .1), (.1, 27.7), (-.3, 27.8),
                          (-.3, 30.6), (-.1, 30.9), (.1, 31.1), (.1, 31.6), (-1.6, 31.65)])
    for k in range(-8, 9):
        a = np.sign(k) * (FIRST_COLUMN + STEP * (abs(k) - .5))
        f = Slant(m, round_(a - 1.6, FACE + .3), round_(a + 1.6, FACE + .3))
        c, wide = f.size / 2, 1.6 if k == 0 else .72
        hole = s.Point(0, 0).buffer(1, quad_segs=2)
        ring = s.affinity.translate(s.affinity.scale(hole, wide + .28, 1), c, 29.25)
        glass = s.affinity.translate(s.affinity.scale(hole, wide, .72), c, 29.25)
        f.relief(STONE, ring.difference(glass), 0, .2)
        f.relief(IRON, glass, .06, .06, "none")
        for q in ((-1, 1) if k == 0 else (1,)):         # the coats of arms between the windows
            if abs(k) < 8:
                g = Slant(m, round_(a + q * 3.65 - 1, FACE + .3), round_(a + q * 3.65 + 1, FACE + .3)) if k else None
                if g:
                    g.box(STONE, g.size / 2 - .4, g.size / 2 + .4, 28.4, 30.1, -.05, .14, (4,))
    # A row of low windows under the roof, and the flagpoles.
    ribbon(m, IRON, [at(*p, 31.6) for p in arc(FACE + 1.6, -62, 62, 17)], [at(*p, 32.8) for p in arc(FACE + 1.6, -62, 62, 17)], way(0, -1))
    for a in COLUMNS:
        p, q = round_(a, FACE + .8)
        turned(m, SASH, p, q, [(.09, 31.7), (.07, 37.6), (0, 37.7)], 4)
    for q in (-1, 1):
        urn(m, q * 26.1, 3, CORNICE, 1.1)


def high_roof(m, n=28):
    """The roof of the crescent, which ends in a hip above each pavilion."""
    limit = 62
    foot = [(-41.9, -.3), (-27.3, -.3), (-27.3, 5), *arc(FACE + 1.6, -limit, limit, n), (27.3, 5), (27.3, -.3), (41.9, -.3)]
    top = [*[(-34.7, 5.2)] * 3, *arc(FACE + 7.5, -limit, limit, n), *[(34.7, 5.2)] * 3]
    z = [32.45, 32.45, 32.45, *[32.8] * (n + 1), 32.45, 32.45, 32.45]
    low, high = [at(*p, h) for p, h in zip(foot, z)], [at(*p, 42) for p in top]
    mid = [at(*(np.array(p) * .72 + np.array(q) * .28), h + (42 - h) * .2) for p, q, h in zip(foot, top, z)]       # flatter at the foot
    for k in (0, -1):
        mid[k] = low[k] * .8 + high[k] * .2
    for a, b in ((low, mid), (mid, high)):
        for i in range(len(a) - 1):
            for t in ([a[i], a[i + 1], b[i + 1]], [a[i], b[i + 1], b[i]]):
                k = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))
                if np.linalg.norm(k) > 1e-6:
                    m.add(TILE, t if k[1] > 0 else t[::-1])
    back = [(-41.9, -.3), (-41.9, 11), *arc(FACE + 10.2, -56, 56, n), (41.9, 11), (41.9, -.3)]
    crest = [*[(-34.7, 5.2)] * 2, *arc(FACE + 7.5, -56, 56, n), *[(34.7, 5.2)] * 2]
    h = [32.45, 32.45, *[38.2] * (n + 1), 32.45, 32.45]
    low, high = [at(*p, k) for p, k in zip(back, h)], [at(*p, 42) for p in crest]
    for i in range(len(low) - 1):
        for t in ([low[i], low[i + 1], high[i + 1]], [low[i], high[i + 1], high[i]]):
            k = np.cross(t[1] - t[0], t[2] - t[0])
            if np.linalg.norm(k) > 1e-6:
                m.add(TILE, t if k[1] > 0 else t[::-1])


# The terrace.
WELL = s.box(20.7, -2.75, 26.7, -.85)          # the stairs from the river walk


def terrace_plan():
    ring = s.Polygon([round_(a, WALL) for a in np.linspace(-90, 90, 61)] + [(33, -30), (-33, -30)])
    return ring.intersection(s.box(-26.9, EDGE, 26.9, 40))


def clipped(r, n):
    """The points of an arc inside the terrace, at even steps."""
    line = s.LineString(arc(r, -89.9, 89.9, 120)).intersection(s.box(-26.9, -.5, 26.9, 40))
    line = max(s.get_parts(line), key=lambda x: x.length)
    points = [line.interpolate(k / n, normalized=True).coords[0] for k in range(n + 1)]
    return points if points[0][0] < points[-1][0] else points[::-1]


def terrace(m, far=False):
    area = terrace_plan()
    n = 6 if far else 14
    # Two flights of broad steps lead up to the columns, along the whole crescent.
    levels = [(21, TERRACE)]
    for r0, r1, z0, z1, count in ((21, 22.8, TERRACE, 9.4, 6), (25.2, 27.3, 9.4, PLATFORM, 7)):
        if levels[-1][0] != r0:
            levels.append((r0, z0))
        for k in range(count) if not far else ():
            rise, tread = (z1 - z0) / count, (r1 - r0) / count
            levels += [(r0 + k * tread, z0 + (k + 1) * rise), (r0 + (k + 1) * tread, z0 + (k + 1) * rise)]
        if far:
            levels.append((r1, z1))
    levels.append((WALL + .7, PLATFORM))         # the floor runs on below the wall, so that no gap opens between them
    for (r0, z0), (r1, z1) in zip(levels, levels[1:]):
        if abs(r1 - r0) < 1e-6:
            line = clipped(r0, n)
            ribbon(m, STONE, [at(*p, z0) for p in line], [at(*p, z1) for p in line], way(0, -1))
        else:
            ribbon(m, STONE, [at(*p, z0) for p in clipped(r0, n)], [at(*p, z1) for p in clipped(r1, n)], way(0, -.3, 1))
    inner = s.Polygon([*clipped(21, n), (26.9, -.5), (26.9, EDGE), (-26.9, EDGE), (-26.9, -.5)]).buffer(0)
    whole = area.difference(s.Polygon([round_(a, 21) for a in np.linspace(-180, 180, 73)]))
    flat(m, STONE, inner.difference(WELL), TERRACE)
    # The ends of the ground beside the steps, which are hidden in the walls of the pavilions.
    flat(m, STONE, whole.difference(WELL).intersection(s.box(-26.9, EDGE, 26.9, 3)), TERRACE - .01)
    # The front wall with its shop windows, and a parapet.
    box(m, STONE, -26.95, 26.95, EDGE, EDGE + .4, DEPTH, 9.55, (0,))
    f = Slant(m, (-26.6, EDGE), (26.6, EDGE))
    if not far:
        f.box(STONE, 0, 53.2, 9.35, 9.6, -.45, .12, (4,))
        for a in (6, 12.5, 19, 26.6, 34.2, 40.7, 47.2):
            f.relief(GLASS, s.box(a - 2.1, 5, a + 2.1, 7.7), .02, .02, "none")
            f.relief(IRON, s.box(a - 2.1, 7.7, a + 2.1, 8), .03, .03, "none")
    # The solid blocks at both ends. The south one hides the stairs.
    box(m, STONE, -26.95, -19.5, EDGE + .4, .4, TERRACE - 1, 10.9, (0,))
    box(m, STONE, 19.5, 26.95, EDGE - .02, WELL.bounds[1], DEPTH, 10.9, (0,))
    a0, b0, a1, b1 = WELL.bounds
    count = 21
    line = [(a0, TERRACE)]
    if far:
        line.append((a1, 4.85))
    else:
        rise, tread = (TERRACE - 4.85) / count, (a1 - a0) / count
        for k in range(count):
            line += [(a0 + k * tread, TERRACE - (k + 1) * rise), (a0 + (k + 1) * tread, TERRACE - (k + 1) * rise)]
    for (a, z), (b, y) in zip(line, line[1:]):
        quad(m, STONE, at(a, b0, z), at(b, b0, y), at(b, b1, y), at(a, b1, z), way(.5, 0, 1))
    quad(m, STONE, at(a0, b1, DEPTH), at(26.95, b1, DEPTH), at(26.95, b1, TERRACE), at(a0, b1, TERRACE), way(0, -1))
    box(m, STONE, a0 - .3, 26.95, b1, -.45, DEPTH, 10.9, (0,))
    for q in (-1, 1):                           # what closes the gap to the pavilion
        quad(m, STONE, at(q * 26.9, WELL.bounds[3] if q > 0 else EDGE, DEPTH), at(q * 26.9, 6, DEPTH), at(q * 26.9, 6, TERRACE), at(q * 26.9, WELL.bounds[3] if q > 0 else EDGE, TERRACE), way(q, 0))


# The other fronts.
def east_centre(m, f):
    """The main entrance on Belvedere Road, with ten tall columns between two pavilions and a high plain wall above."""
    size, mid = f.size, f.size / 2
    doors = [s.box(c - 1.35, DEPTH + .3, c + 1.35, 9.15) for c in (4.45, 12.75, size - 12.75, size - 4.45)]
    main = s.box(mid - 1.45, DEPTH + .3, mid + 1.45, 10)
    f.relief(STONE, s.box(0, DEPTH, size, 10.9).difference(s.union_all([*doors, main])), -.8, 0, "holes")
    for hole in (*doors, main):
        f.relief(IRON, hole, -.8, -.8, "none")
    f.box(STONE, 0, size, 10.35, 10.9, 0, .3, (4,))
    grooves(f, 0, size, 6.4, 10, .8, [h.buffer(.02) for h in (*doors, main)])
    g = shifted(f, -1.9)
    holes = []
    for c in (4.45, 12.75, mid, size - 12.75, size - 4.45):
        group = s.box(c - 2.1, 15.9, c + 2.1, 21.8)
        holes.append(group)
        g.relief(STONE, group, -.35, -.35, "none")
        lights(g, c, 15.9, 21.8, -.32, .62, .42, 1.63, (18.3, 19.7))
        if c == mid:
            arch = arched(c, 2, 10.9, 12.2, 14.1)
            holes.append(arch)
            g.relief(GLASS, arch, -.35, -.35, "none")
            fan(g, c, 12.2, 2.1, 3.3, 9, .2)
        else:
            for q, half in ((-1.63, .32), (0, .6), (1.63, .32)):
                holes.append(window(g, c + q, half, 10.95, 14, -.3, 2, 4))
            hood(g, c, 14.4)
    for c in (8.57, 16.88, size - 16.88, size - 8.57):
        holes += [window(g, c, .35, a, b, -.3, 2, 3) for a, b in ((15.9, 18), (19.8, 21.8))]
    g.relief(STONE, s.box(0, 10.8, size, CAPITAL + .3).difference(s.union_all(holes)), -.35, 0, "holes")
    for k in (1.22, 7.57, 9.58, 15.89, 17.87):
        for c in (k, size - k):
            ionic(m, *plan(f.a + f.along * c - f.out * .65), 10.9, CAPITAL, .57, plan(f.out, True))
    # The portal with its pediment.
    for q in (-1, 1):
        f.box(STONE, mid + q * 2.1 - .5, mid + q * 2.1 + .5, DEPTH, 10.9, 0, .7, (4,))
    f.box(STONE, mid - 3.5, mid + 3.5, 10.9, 11.4, -.6, 1)
    f.pediment(STONE, mid - 3.6, mid + 3.6, 11.5, 1.45, -.6, 1)
    # The floor behind the columns, the ceiling, the entablature and the wall above it.
    corner = [plan(f.a + f.along * x + f.out * y) for x, y in ((0, 0), (size, 0), (size, -1.9), (0, -1.9))]
    flat(m, STONE, s.Polygon(corner), 10.9)
    flat(m, STONE, s.Polygon(corner), CAPITAL, False)
    for x, look in ((0, 1), (size, -1)):
        p, q = plan(f.a + f.along * x), plan(f.a + f.along * x - f.out * 2.3)
        quad(m, STONE, at(*p, 10.8), at(*q, 10.8), at(*q, CAPITAL), at(*p, CAPITAL), way(*(plan(f.along, True) * look)))
    f.relief(STONE, s.box(0, CAPITAL, size, 25), 0, 0, "none")
    f.box(STONE, 0, size, CORNICE, 29.3, -1.8, -.3, (0, 4))
    h = shifted(f, -1.7)
    h.box(STONE, .6, size - .6, 27, 35, -1, 0, (0,))
    h.box(STONE, .3, size - .3, 35, 35.4, -1.2, .35)
    for k in range(5):
        c = mid + (k - 2) * 8.6
        if k == 2:
            h.box(COPPER, c - .7, c + .7, 32.8, 34.4, 0, .4, (4,))
        else:
            h.bump(STONE, c, 34.2, .45, 0, .45)
        p = plan(f.a + f.along * c - f.out * 1.5)
        turned(m, SASH, *p, [(.12, 29 if k == 2 else 34.3), (.08, 45 if k == 2 else 42.5), (0, 45.2 if k == 2 else 42.7)], 4)


def street_steps(m, soft=False):
    """The steps in front of the entrances on Belvedere Road. The ground covers the lowest where it lies higher."""
    a, b = (27.2, 92.34), (-16, 97.8)
    count, tread, rise = 11, .3, .165
    rows = [(0, 5), (1, 5)]
    if soft:
        rows += [(1 + count * tread, 5 - count * rise), (1 + count * tread, DEPTH)]
    else:
        for k in range(count):
            rows += [(1 + k * tread, 5 - (k + 1) * rise), (1 + (k + 1) * tread, 5 - (k + 1) * rise)]
        rows.append((1 + count * tread, DEPTH))
    band(m, STONE, [a, b], [(d, z) for d, z in rows][::-1])
    for end_, step in ((a, 1), (b, -1)):
        points = [at(*offset([a, b], d)[0 if step > 0 else 1], z) for d, z in rows] + [at(*end_, DEPTH)]
        for k in range(1, len(points) - 1):
            t = [points[0], points[k], points[k + 1]]
            n = np.cross(t[1] - t[0], t[2] - t[0])
            if np.linalg.norm(n) > 1e-6:
                m.add(STONE, t if np.dot(n, way(step, 0)) > 0 else t[::-1])


def gate_shape(c, floor=DEPTH - 1):
    return arched(c, GATE_HALF, floor, 12.3, 14.9, 8)


def passage(m, steps=8):
    """The way from Westminster Bridge Road into the first court, open for people and cars."""
    (p0, q0), (p1, q1) = GATE
    a, b = np.array([p0, q0]), np.array([p1, q1])
    n = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a)
    shape = [(-GATE_HALF, None), *((GATE_HALF * np.cos(t), 12.3 + 2.6 * np.sin(t)) for t in np.linspace(np.pi, 0, steps + 1)), (GATE_HALF, None)]
    rows = [[at(*(c + n * x), floor - .5 if z is None else z) for x, z in shape] for c, floor in ((a, STREET), (b, COURT_FLOOR))]
    middle = [at(*c, 10) for c in (a, b)]
    for i in range(len(shape) - 1):
        spot = (rows[0][i] + rows[0][i + 1]) / 2
        quad(m, STONE, rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i], middle[0] - spot)
    out = a + np.array([.95, -.05])             # it meets the deck of the street
    for (c, z), (d, y) in (((out, STREET - .04), (a, STREET)), ((a, STREET), (b, COURT_FLOOR))):
        quad(m, LEAD, at(*(c - n * GATE_HALF), z), at(*(c + n * GATE_HALF), z), at(*(d + n * GATE_HALF), y), at(*(d - n * GATE_HALF), y), way(0, 0, 1))
    for q in (-1, 1):
        quad(m, STONE, *(at(*(c + n * q * GATE_HALF), z) for c, z in ((out, DEPTH), (a, DEPTH), (a, STREET), (out, STREET - .04))), way(*(n * q)))
    quad(m, STONE, *(at(*(out + n * x), z) for x, z in ((-GATE_HALF, DEPTH), (GATE_HALF, DEPTH), (GATE_HALF, STREET - .04), (-GATE_HALF, STREET - .04))), way(1, 0))


def south_front(m, f, far=False):
    """The front to Westminster Bridge Road, with the gate in its middle."""
    size = f.size
    c = 38.05                                   # the gate lies in the line of the road in OSM
    if far:
        f.relief(STONE, s.box(0, DEPTH, size, CORNICE).difference(gate_shape(c)), 0, 0, "none")
        return
    centres = [c + q * (4.75 + 3.93 * k) for q in (-1, 1) for k in range(6)]
    gate = gate_shape(c)
    oculus = s.Point(c, 20.3).buffer(.85, quad_segs=4)
    top = s.box(c - 1.3, 23, c + 1.3, 24.6)
    f.relief(GLASS, oculus, -.28, -.28, "none"), f.relief(GLASS, top, -.28, -.28, "none")
    f.relief(STONE, oculus.buffer(.35).difference(oculus), 0, .25)
    for q in (-1, 1):
        f.box(STONE, c + q * 1.7 - .3, c + q * 1.7 + .3, 18.6, 22, 0, .3, (4,))
        f.box(STONE, c + q * 3.9 - .9, c + q * 3.9 + .9, DEPTH, 9.4, 0, 1.6, (4,))
        turned(m, IRON, *plan(f.a + f.along * (c + q * 3.9) + f.out * .9), [(.3, 9.4), (.12, 9.9), (.1, 12), (.35, 12.2), (.3, 12.9), (0, 13.2)], 6)
    fan(f, c, 12.3, 2.7, 3.9, 13, .16)
    wing(f, 13.4, size - 13.35, centres, [gate, oculus, top], gap=c)
    end(f, 0, 13.4, gate=False), end(f, size - 13.35, size, gate=False)


def courts(m, far=False):
    """The first court, which people reach through the gate, and the plain walls of the others."""
    ring = COURT
    lines = [Slant(m, a, b) for a, b in zip(ring[::-1], ring[::-1][1:] + ring[::-1][:1])]
    for f in lines:
        a, b = plan(f.a), plan(f.a + f.along * f.size)
        north, south = max(a[0], b[0]) < 41, min(a[0], b[0]) > 71
        top = CORNICE if north or south else FLAT
        wall = s.box(0, DEPTH, f.size, top)
        hole, extra = s.Polygon(), []
        if south:                               # the wall of the passage, in two pieces that share a corner
            along_ = np.dot(np.array(GATE[1]) - a, (b - a) / f.size)
            if -2 < along_ < f.size + 2:
                hole = gate_shape(along_)
        if not far:
            count = round((f.size - 1.5) / BAY)
            centres = [c for c in spread(.7, f.size - .7, max(1, count)) if hole.is_empty or abs(c - along_) > 3.4]
            if north:
                c = 21.4 if a[1] < b[1] else f.size - 21.4
                door = arched(c, 2.25, DEPTH + .3, 12, 14.3)
                f.relief(IRON, door, -.28, -.28, "none")
                f.relief(GLASS, s.box(c - 1.6, COURT_FLOOR, c + 1.6, 11.5), -.24, -.24, "none")
                fan(f, c, 12, 2.35, 3.2, 11, .15)
                centres, extra = [x for x in centres if abs(x - c) > 4], [door]
            for c in centres:                   # plain windows
                for foot, top_ in (FIRST, SECOND, THIRD, FOURTH):
                    f.relief(GLASS, s.box(c - .76, foot, c + .76, top_), .02, .02, "none")
                    f.relief(SASH, s.box(c - .05, foot, c + .05, top_), .04, .04, "none")
            if hole.is_empty:
                f.box(STONE, 0, f.size, STRING - .25, STRING, 0, .14, (4,))
        shape = wall.difference(s.union_all([hole, *extra]))
        f.relief(STONE, shape, -.28, 0, "holes" if extra else "none")
    flat(m, LEAD, s.Polygon(ring), COURT_FLOOR)
    for shape, floor in ((SOUTH_COURTS[0], COURT_FLOOR + .2), (SOUTH_COURTS[1], COURT_FLOOR + .2), (NORTH_COURT, None), (FAR_COURT, None), (MIDDLE, 18.5), (YARD, 7), (SOUTH_LINK, 18.9)):
        inside(m, shape, floor or DEPTH)
        if floor:
            area = s.Polygon(shape)
            flat(m, LEAD, area.difference(s.Polygon(YARD)) if shape is MIDDLE else area, floor)
    # What stands in the courts: the club, the round hall and two low links.
    club = [(1.8 + p, q) for p, q in ((-14.3, 44.5), (-14.3, 56), (-8, 63.2), (5.8, 62.6), (10.9, 55), (10.4, 42.9), (4.5, 37.5), (-9.2, 38))]
    prism(m, STONE, club, 18.4, 26)
    pyramid(m, LEAD, club, 26, 27.6)
    (p, q), r = HALL
    turned(m, STONE, p, q, [(r, DEPTH), (r, 30.9)], 8 if far else 12)
    turned(m, LEAD, p, q, [(r, 30.9), (3, 32.8), (0, 33)], 8 if far else 12)
    box(m, STONE, p - 5.5, p + 5.5, 39, 73, DEPTH, 17, (0,))
    box(m, STONE, -56.5, -34, 53, 57, DEPTH, 13, (0,))
    box(m, STONE, -38, -33.5, 38, 69, DEPTH, 18.5, (0,))


def level(p, q):
    """The height of the roofs and of the floors of the courts at a point behind the fronts."""
    for z, rings in ((DEPTH, [COURT, NORTH_COURT, FAR_COURT]), (7, [YARD]), (18.5, [MIDDLE]), (18.9, [SOUTH_LINK]), (COURT_FLOOR + .2, SOUTH_COURTS), (33.6, LOW)):
        if any(s.contains_xy(s.Polygon(ring), p, q) for ring in rings):
            return z
    return FLAT


def inside(m, ring, foot):
    """The walls round a court or a low roof, which look into it, up to what lies behind them."""
    ring = np.asarray(s.geometry.polygon.orient(s.Polygon(ring), -1).exterior.coords)
    for a, b in zip(ring, ring[1:]):
        look = np.array([(b - a)[1], -(b - a)[0]])
        top = level(*((a + b) / 2 - look / np.linalg.norm(look) * .1))
        if top < foot + .01:
            continue
        quad(m, STONE, at(*a, foot), at(*b, foot), at(*b, top), at(*a, top), way(*look))


def prism(m, name, ring, z0, z1):
    ring = np.asarray(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)
    for a, b in zip(ring, ring[1:]):
        quad(m, name, at(*a, z0), at(*b, z0), at(*b, z1), at(*a, z1), way((b - a)[1], -(b - a)[0]))


def pyramid(m, name, ring, z0, z1):
    c = at(*np.mean(ring, axis=0), z1)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        t = [at(*a, z0), at(*b, z0), c]
        m.add(name, t if np.cross(t[1] - t[0], t[2] - t[0])[1] > 0 else t[::-1])


def roofs(m, far=False):
    """The flat roofs behind the ridges, the tiles on both sides of the first court and the high part behind the crescent."""
    whole = s.Polygon([*EAVES, (-42.3, 12), *arc(FACE + 10, -56, 56, 8 if far else 16), (42.3, 12)]).buffer(0)
    main = whole.intersection(s.Polygon([*EAVES, (-42.3, -40), (42.3, -40)]).buffer(-8.3, join_style="mitre"))
    holes = [s.Polygon(x) for x in (*SOUTH_COURTS, SOUTH_LINK, NORTH_COURT, FAR_COURT, MIDDLE)]
    strip = lambda a, b: s.Polygon([a, b, *offset([a, b], -8.2)[::-1]])      # below the tiles beside the first court
    first = s.union_all([s.Polygon(COURT), strip(COURT[1], COURT[4]), strip(COURT[3], COURT[2])]).buffer(0)
    high = s.Polygon([*arc(FACE + 10.1, -40, 40, 6 if far else 12), (24, 39.4), (12, 39.4), (12, 35.8), (-24, 35.8)]).buffer(0)
    low, small = (s.Polygon(x) for x in LOW)
    flat(m, LEAD, main.difference(s.union_all([*holes, first, high, low, small])), FLAT)
    for ring in LOW:
        flat(m, LEAD, s.Polygon(ring), 33.6)
        inside(m, ring, 33.6)
    # The ledges in front of the roof where the outline steps out.
    ledge = s.Polygon(LINE).difference(s.union_all([s.Polygon([*EAVES, (-42.3, -40), (42.3, -40)]).buffer(-.6, join_style="mitre"), s.box(-43, -5, 43, 40)]))
    flat(m, LEAD, ledge, PARAPET + .04)
    # A low ridge between the two courts in the north.
    ridge, foot = [at(-62.5, 42, 37), at(-59.5, 75, 37)], [at(p, q, 33.6) for p, q in ((-66.3, 38.5), (-58.7, 38.5), (-55.7, 78.5), (-63.3, 78.5))]
    for t in ([foot[1], foot[2], ridge[1]], [foot[1], ridge[1], ridge[0]], [foot[3], foot[0], ridge[0]], [foot[3], ridge[0], ridge[1]], [foot[0], foot[1], ridge[0]], [foot[2], foot[3], ridge[1]]):
        m.add(TILE, t if np.cross(t[1] - t[0], t[2] - t[0])[1] > 0 else t[::-1])
    flat(m, LEAD, high.difference(s.Polygon(MIDDLE)), 38.2)
    prism(m, LEAD, list(high.exterior.coords)[:-1], FLAT, 38.2)
    for p0, p1, q0, q1 in ((33.5, 41, 17.3, 23.7), (-40.5, -30, 16.6, 26)):         # two tall plant rooms
        box(m, WORN, p0, p1, q0, q1, FLAT, 40, (0,))
    box(m, WORN, -78, -65.5, 85.5, 94, FLAT, 40.2, (0,))
    if not far:
        box(m, WORN, -98, -93.5, 30, 42, FLAT, 38.8, (0,))
        box(m, WORN, -95.5, -90.5, 72, 84.5, FLAT, 38.8, (0,))
    for line, wall in (([(74.6, 76), (71.2, 17)], (COURT[1], COURT[0], COURT[4])), ([(37.4, 18.5), (40.5, 77.5)], (COURT[3], COURT[2]))):
        tiles(m, line, capped=True)
        band(m, STONE, wall, [(0, 26.1), (.45, 26.3), (.45, PARAPET), (-.8, PARAPET + .1)])


def spire(m, far=False):
    """The copper tower on the ridge, with a bell stage that is open on all sides."""
    p, q = .3, 30.4
    square = lambda h: [(p - h, q - h), (p + h, q - h), (p + h, q + h), (p - h, q + h)]
    if far:
        band(m, COPPER, square(1), [(2.05, 35.5), (2.2, 44.9), (1.85, 48.4), (1.4, 48.7), (1.5, 54.7), (.55, 57.9), (-.7, 59.8)], True)
        turned(m, COPPER, p, q, [(.35, 59.7), (.35, 60.8), (0, 63.6)], 4)
        return
    band(m, COPPER, square(1), [(2.05, 35.5), (1.95, 44.5), (2.35, 44.7), (2.35, 45), (1.9, 45.2), (1.85, 48), (2, 48.2), (2, 48.45), (1.4, 48.7)], True)
    for f in [Slant(m, a, b) for a, b in zip(square(2.4), square(2.4)[1:] + square(2.4)[:1])]:
        c = 2.4
        hole = arched(c, .62, 48.7, 52)
        f.relief(COPPER, s.box(0, 48.6, 4.8, 54.2).difference(hole), -.5, 0, "holes")
        f.relief(COPPER, hole.buffer(.2).difference(hole).intersection(s.box(0, 48.7, 5, 60)), 0, .1)
        for x in (.35, 1.25, 3.55, 4.45):
            f.box(COPPER, x - .22, x + .22, 48.8, 54, 0, .2, (4,))
        f.relief(IRON, s.box(c - .25, 55.9, c + .25, 57.3), -.75, -.75, "none")
        f.box(COPPER, c - 1.8, c + 1.8, 45.8, 47.6, -.5, -.45, (4,))
        # The inside of the bell stage, so that one sees through it.
        g = shifted(f, -.5)
        back = s.box(.5, 48.6, 4.3, 54.2).difference(hole)
        for t in s.get_parts(s.constrained_delaunay_triangles(back)):
            v = g.map(np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3], 0)
            m.add(COPPER, v if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), g.normal) < 0 else v[::-1])
    flat(m, COPPER, s.Polygon(square(2.4)), 48.7)
    flat(m, COPPER, s.Polygon(square(2.4)), 54.1, False)
    band(m, COPPER, square(1), [(1.4, 54.1), (1.55, 54.2), (1.55, 54.4), (1.85, 54.6), (1.85, 54.85), (1.4, 55), (1, 55.6), (.68, 56.6), (.55, 57.8), (.75, 57.9), (.75, 58.2), (.3, 58.5), (-.3, 59),
                                (-.75, 59.7), (-.85, 60)], True)
    turned(m, COPPER, p, q, [(.12, 59.8), (.34, 60.2), (.4, 60.5), (.28, 60.8), (.08, 61), (.06, 63.5), (0, 63.6)], 6)
    m.hexa(IRON, [at(p + a, q + b, z) for z in (61.9, 62) for a, b in ((-.8, -.05), (.8, -.05), (.8, .05), (-.8, .05))])
    m.hexa(IRON, [at(p + a, q + b, z) for z in (62.8, 63.2) for a, b in ((-.5, -.05), (.4, -.05), (.4, .05), (-.5, .05))])


def footbridge(m):
    """The bridge from the north front to the terrace beside it, on the outline in OSM."""
    ring = [(-109.4, 41.6), (-109.4, 47), (-123.7, 47.8), (-123.9, 42.4)]
    c = [at(*p, z) for z in (5.4, 6) for p in ring]
    m.hexa(STONE, c)
    for a, b in ((ring[1], ring[2]), (ring[3], ring[0])):
        a, b = np.array(a), np.array(b)
        n = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a) * .15
        m.hexa(STONE, [at(*p, z) for z in (5.4, 7.05) for p in (a + n, b + n, b - n, a - n)])
    for p in (-121,):
        box(m, STONE, p - .5, p + .5, 42.6, 47.6, DEPTH, 5.4, (0, 1))


def full():
    m = Model(MATERIALS)
    walls = [Slant(m, a, b) for a, b in zip(LINE, LINE[1:])]
    names = ("side", "pavilion", "side", "river", "south", "end", "gap", "street", "gap", "house", "gap", "centre", "gap", "house", "gap", "street", "gap", "end", "north", "river", "side", "pavilion", "side")
    for k, (f, kind) in enumerate(zip(walls, names)):
        size = f.size
        if kind == "side":
            side(f, 0, size)
        elif kind == "pavilion":
            pavilion(m, f, 0, size)
        elif kind == "house":
            pavilion(m, f, 0, size, gate=False)
        elif kind == "gap":
            f.relief(STONE, s.box(0, DEPTH, size, CORNICE), 0, 0, "none")
        elif kind == "end":
            end(f, 0, size, gate=False)
        elif kind == "centre":
            east_centre(m, f)
        elif kind == "south":
            south_front(m, f)
        elif kind == "river":
            south = k < 10
            a, b = (0, size - 14) if south else (14, size)
            centres = [1.8, *(5.6 + BAY * n for n in range(14))]
            centres = centres if south else [size - c for c in centres]
            door = s.box(centres[7] - .95, DEPTH + .3, centres[7] + .95, 9.25)
            f.relief(IRON, door, -.28, -.28, "none")
            f.box(STONE, centres[7] - 1.7, centres[7] + 1.7, 10.2, 10.5, 0, 1.1)
            f.box(IRON, centres[7] - 1.6, centres[7] + 1.6, 10.5, 11.4, .95, 1, (0,))
            wing(f, a, b, centres, [door])
            end(f, *((b, size) if south else (0, a)))
            for c in (centres[4], centres[9]):          # the rain pipes
                f.box(IRON, c + BAY / 2 - .09, c + BAY / 2 + .09, DEPTH, 25, 0, .18, (0, 1, 4))
        elif kind == "street":
            wing(f, 0, size, spread(.6, size - .6, 16))
        elif kind == "north":
            wing(f, 13.4, size - 13.4, spread(13.4, size - 13.4, 21), hoods=False)
            end(f, 0, 13.4, gate=False), end(f, size - 13.4, size, gate=False)
    crescent(m)
    terrace(m)
    crown(m)
    high_roof(m)
    courts(m)
    roofs(m)
    passage(m)
    street_steps(m)
    spire(m)
    footbridge(m)
    tiles(m, EAVES, capped=True)
    for c in CHIMNEYS:
        chimney(m, *c)
    # The dormers: one in each bay, and a smaller one above each second bay.
    river_s, south, street, north, river_n = (Slant(m, a, b) for a, b in zip(EAVES, EAVES[1:]))
    row = [1.8, *(5.6 + BAY * n for n in range(14))]
    for f, low, end_ in ((river_s, row, 63.6), (river_n, [river_n.size - c for c in row], river_n.size - 63.6)):
        dormers(f, low, [low[k] for k in range(1, 15, 2)])
        dormer(f, end_, 1, 1.15, 27.2, 29.5, True)
    c = 38.05
    low = [c + q * (4.75 + 3.93 * k) for q in (-1, 1) for k in range(6)] + [c]
    dormers(south, low, [c + 7.9 * k for k in range(-3, 4)])
    dormers(north, spread(13.4, north.size - 13.4, 21), spread(13.4, north.size - 13.4, 10))
    for a, b in ((13.8, 76), (134.9, 196.5)):
        dormers(street, spread(a, b, 16), spread(a, b, 8))
    for f in (south, north):
        for a in (6.7, f.size - 6.7):
            dormer(f, a, 1, 1.15, 27.2, 29.5, True)
    for f, a in ((street, 6.5), (street, street.size - 7)):
        dormer(f, a, 1, 1.15, 27.2, 29.5, True)
    for f, a in ((river_s, 63.6), (river_n, river_n.size - 63.6), (south, 6.7), (south, south.size - 6.7), (north, 6.7), (north, north.size - 6.7)):
        for q in (-1, 1):
            urn(m, *plan(f.a + f.along * (a + q * 4.2) + f.out * .1), PARAPET)
    for line in ([(74.6, 76), (71.2, 17)], [(37.4, 18.5), (40.5, 77.5)]):
        f = Slant(m, *line)
        dormers(f, spread(11, 49, 10), spread(11, 49, 5))
    return m


def far():
    """The simple file. It is the solid shape as well, so the terrace, the colonnade and the passage are open."""
    m = Model(MATERIALS)
    walls = [Slant(m, a, b) for a, b in zip(LINE, LINE[1:])]
    dark = lambda f, a, half, z0, z1, name=GLASS: f.relief(name, s.box(a - half, z0, a + half, z1), .04, .04, "none")
    for k, f in enumerate(walls):
        size = f.size
        if k == 4:
            south_front(m, f, True)
        else:
            f.relief(STONE, s.box(0, DEPTH, size, 24.9), 0, 0, "none")
        if k in (3, 19):
            centres = [1.8, *(5.6 + BAY * n for n in range(14))]
            for c in centres if k == 3 else [size - c for c in centres]:
                dark(f, c, .55, FIRST[0], THIRD[1])
            dark(f, 63.6 if k == 3 else size - 63.6, 1, 10.7, 20.3)
        elif k in (4, 18, 7, 15):
            a, b, n = {4: (13.4, size - 13.4, 13), 18: (13.4, size - 13.4, 12), 7: (.6, size - .6, 16), 15: (.6, size - .6, 16)}[k]
            for c in spread(a, b, n):
                if k != 4 or abs(c - 38.05) > 3.5:
                    dark(f, c, .55, FIRST[0], THIRD[1])
            if k in (4, 18):
                for c in (6.7, size - 6.7):
                    dark(f, c, 1, 10.7, 20.3)
        elif k in (1, 9, 13, 21):
            dark(f, size / 2, 1.8, 11.1, 21.5)
            dark(f, size / 2, 2, 27.1, 29, GLASS)
        elif k == 11:
            for c in (4.45, 12.75, size / 2, size - 12.75, size - 4.45):
                f.relief(WORN, s.box(c - 2.9, 11, c + 2.9, CAPITAL), .04, .04, "none")
                f.relief(IRON, s.box(c - 1.35, DEPTH, c + 1.35, 9.15), .04, .04, "none")
            h = shifted(f, -1.7)
            h.box(STONE, .3, size - .3, 26, 35.4, -1, 0, (0,))
    band(m, STONE, LINE, [(0, 24.9), (.85, CORNICE), (.1, PARAPET), (-.8, PARAPET)])
    for ring in ATTICS:
        band(m, STONE, ring, [(0, CORNICE), (.1, 32.3)], True)
        flat(m, LEAD, s.Polygon(offset(ring, .1, True)), 32.3)
    # The crescent.
    n = 8
    edge = np.degrees(np.arcsin(26.9 / FACE))
    band(m, STONE, arc(WALL, -63, 63, n), [(0, DEPTH), (0, CAPITAL)])
    for a0, a1 in zip(sorted(COLUMNS), sorted(COLUMNS)[1:]):
        f = Slant(m, round_(a0, WALL - .1), round_(a1, WALL - .1))
        dark(f, f.size / 2, 1.7 if a0 == -FIRST_COLUMN else .7, PLATFORM, 22 if a0 != -FIRST_COLUMN else 17)
    ribbon(m, STONE, [at(*p, CAPITAL) for p in arc(FACE - .02, -64, 64, n)], [at(*p, CAPITAL) for p in arc(WALL, -64, 64, n)], way(0, 0, -1))
    band(m, STONE, arc(FACE, -edge, edge, n), [(0, CAPITAL), (.1, 25), (.95, CORNICE), (-.2, 27.7), (0, 31.6), (-1.6, 31.7), (-1.6, 32.8)])
    for a in COLUMNS:
        p, q = round_(a, RING)
        turned(m, STONE, p, q, [(.6, PLATFORM), (.6, CAPITAL)], 4, np.pi / 4)
    terrace(m, True)
    high_roof(m, 8)
    courts(m, True)
    roofs(m, True)
    passage(m, 4)
    street_steps(m, True)
    spire(m, True)
    footbridge(m)
    tiles(m, EAVES, capped=True)
    for p, q, a, b, top in CHIMNEYS:
        box(m, STONE, p - a, p + a, q - b, q + b, 32, top, (0,))
    river_s, south, street, north, river_n = (Slant(m, a, b) for a, b in zip(EAVES, EAVES[1:]))
    for f, a, b in ((river_s, .8, 57.8), (river_n, river_n.size - 57.8, river_n.size - .8), (south, 13.4, south.size - 13.4), (north, 13.4, north.size - 13.4), (street, 13.8, 76), (street, 134.9, 196.5)):
        f.box(COPPER, a, b, 27.4, 29, -1.8, -1, (0, 4))
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
far().save(here.with_name(here.stem + "-far.glb"))
