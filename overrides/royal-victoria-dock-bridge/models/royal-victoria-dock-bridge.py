"""Royal Victoria Dock Bridge, an upside-down cable truss on two pairs of legs.

u runs along the bridge from its middle to the south, v across it to the west and z up from the dock water.
The two ends are the same shape, turned by half a turn. End frames therefore have u towards the quay and
the tower on the side where v is below zero. Sizes come from ten photos. The cameras of five side views were
solved together, with the scale from the mapped line, and those of five near views were then fitted to the result.
"""

from pathlib import Path

import numpy as np
from kit import Model

# Heights above Ordnance Datum from the EA LiDAR survey: the ground where people step on at each end, and the
# wooden walkway at the foot of the north tower.
SOUTH_QUAY, NORTH_QUAY, NORTH_WALK = 5.88, 6.05, 6.05
# Where z = 0 lies. The survey has the water at 3.9 and the top of the floor at 20 near the ends and 20.6 in the
# middle, on the white hump. The heights from the photos fit those tops best from here, to 0.25 m.
DATUM = 4.1
SEABED = -6.5 - DATUM

POINT = np.array([540715, 180536])
NORTH, SOUTH = np.array([540691.58, 180605.16]), np.array([540738.1, 180465.73])   # way/17687654
MIDDLE = (NORTH + SOUTH) / 2 - POINT
ALONG = (SOUTH - NORTH) / np.linalg.norm(SOUTH - NORTH)
ACROSS = np.array([ALONG[1], -ALONG[0]])

MATERIALS = {"white": (0xE4E5E1, .05, .5), "steel": (0xBDBEB8, .1, .55), "panel": (0x929089, .3, .5),
             "timber": (0x62594F, 0, .9), "tower": (0x7C8083, .15, .55), "concrete": (0x8E897D, 0, .9),
             "dark": (0x464A4E, .05, .7), "glass": (0x6F7F86, .15, .3)}

BAY = 25.5
MASTS = [(12.75, 26.0, .2), (38.25, 35.6, .28), (63.75, 45.1, .42)]     # u, top, radius
LAST, NOSE, END = 63.75, 88.8, 76.5
TIP, TIP_Z = 4.05, 15.5
RIB = BAY / 12
DECK = 15.6                                                            # floor from the last masts to the ends

# Towers: near and far end, face to the bridge and outer face, foot and top.
U0, U1, V0, V1, FOOT, TOP = 67.95, 74.85, -5.15, -8.85, .3, 19.5
WALL = .25
DOOR = (72.55, 74.2)
FLIGHTS, INNER = 8, 69.8
LANES = ((-5.4, -6.9), (-7.1, -8.6))
PIER = (-1.3, 4.3)
UP = np.array([0., 0., 1.])


def floor(u):
    return 16.15 - (16.15 - DECK) * min(1, abs(u) / LAST) ** 2


def half(u):
    """From the middle to the edge of the floor."""
    return 2.85 - .9 * max(0, abs(u) - LAST) / (END - LAST)


class Frame:
    """turn is 1 for the south end and the middle, and -1 for the north end."""
    def __init__(self, m, turn=1):
        self.m, self.turn = m, turn

    def __call__(self, p):
        p = np.asarray(p, float)
        e = MIDDLE + self.turn * (p[..., :1] * ALONG + p[..., 1:2] * ACROSS)
        return np.stack([e[..., 0], p[..., 2] + DATUM, -e[..., 1]], -1)

    def hexa(self, name, corners, skip=()):
        self.m.hexa(name, self(corners), skip)

    def box(self, name, u, v, z, skip=()):
        """Faces for skip: 0 bottom, 1 top, 2 low v, 3 high u, 4 high v, 5 low u."""
        (u0, u1), (v0, v1) = sorted(u), sorted(v)
        self.hexa(name, [(a, b, h) for h in z for a, b in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], skip)

    def loft(self, name, rows, caps=True):
        rows = self(rows)
        a, b = rows[:-1], rows[1:]
        c, d = np.roll(a, -1, 1), np.roll(b, -1, 1)
        sides = np.concatenate([np.stack([a, c, d], 2).reshape(-1, 3, 3), np.stack([a, d, b], 2).reshape(-1, 3, 3)])
        ends = np.array([[r[0], r[i], r[i + 1]] for r in (rows[0][::-1], rows[-1]) for i in range(1, rows.shape[1] - 1)])
        t = np.concatenate([sides, ends]) - rows.mean((0, 1))
        inside_out = np.einsum("ij,ij->", t[:, 0], np.cross(t[:, 1], t[:, 2])) < 0
        t = np.concatenate([sides, ends]) if caps else sides
        self.m.add(name, t[:, ::-1] if inside_out else t)

    def bar(self, name, a, b, r, n=3, caps=False, r1=None):
        """A round bar with n sides."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        p = np.cross(d, UP if abs(d[2]) < .9 else (1, 0, 0)); p /= np.linalg.norm(p)
        q = np.cross(d, p)
        t = (np.arange(n) + .5) * 2 * np.pi / n
        ring = np.cos(t)[:, None] * p + np.sin(t)[:, None] * q
        self.loft(name, [a + ring * r, b + ring * (r if r1 is None else r1)], caps)

    def turned(self, name, u, v, rows, n=10):
        """A round solid on an upright axis, from (radius, z) pairs."""
        t = (np.arange(n) + .5) * 2 * np.pi / n
        self.loft(name, [np.stack([u + r * np.cos(t), v + r * np.sin(t), np.full(n, float(z))], 1) for r, z in rows])


def rods(f, a, b, gap=.15, r=.065):
    """Two rods, one over the other. A pair that stands upright is side by side along the bridge."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    side = np.cross(b - a, (0, 1, 0))
    side *= gap / np.linalg.norm(side)
    for q in (-1, 1):
        f.bar("steel", a + q * side, b + q * side, r)


def rail(f, a, b, out, far, posts=0, reach=.12):
    """The railing over the floor's edge from a to b. It leans in, and out points away from the floor."""
    a, b, out = np.asarray(a, float), np.asarray(b, float), np.array([*out, 0.])
    def strip(name, low, high, skip=()):
        """low and high: inner side, outer side, height."""
        f.hexa(name, [p + out * d + UP * z for d0, d1, z in (low, high) for p, d in ((a, d0), (b, d0), (b, d1), (a, d1))], skip)
    if far:
        return strip("panel", (-.1, .42, -.3), (-.1, .42, 1.1))
    strip("panel", (.03, .09, .08), (-.09, -.03, .58), (0,))
    strip("panel", (-.11, -.05, .66), (-.18, -.12, .96), (0,))
    strip("timber", (-.33, -.05, 1.06), (-.33, -.05, 1.16))
    strip("steel", (-.02, .1, -.2), (-.02, .1, .05), ())
    for k in range(posts):
        c = a + (b - a) * k / posts
        f.bar("steel", c + out * reach - UP * .25, c - out * .17 + UP * 1.08, .06, 4)


def deck(f, stations, far, gap=None):
    """Floor, spine, ribs and rails through a row of places along the bridge. gap is an opening on the tower's side."""
    s = [(u, half(u), floor(u)) for u in stations]
    if far:
        f.loft("timber", [[(u, -h, z), (u, h, z), (u, h, z - .3), (u, -h, z - .3)] for u, h, z in s])
        f.loft("steel", [[(u, -1.15, z - .28), (u, 1.15, z - .28), (u, .85, z - 1), (u, -.85, z - 1)] for u, h, z in s])
    else:
        f.loft("timber", [[(u, -h, z), (u, h, z), (u, h, z - .12), (u, -h, z - .12)] for u, h, z in s])
        for q in (-1, 1):
            f.loft("steel", [[(u, q * v, z + d) for v, d in ((.07, -.12), (1.15, -.12), (1.18, -.36), (.88, -.42), (.85, -1), (.07, -1))]
                             for u, h, z in s])
        f.loft("dark", [[(u, v, z + d) for v, d in ((-.08, -.12), (.08, -.12), (.08, -.8), (-.08, -.8))] for u, h, z in s])
    if far and not gap:
        for q in (-1, 1):
            f.loft("panel", [[(u, q * (h + d), z + y) for d, y in ((-.1, -.3), (.42, -.3), (.42, 1.1), (-.1, 1.1))] for u, h, z in s])
        return
    for (u, h, z), (w, k, y) in zip(s, s[1:]):
        for q in (-1, 1):
            pieces = [(u, w)]
            if gap and q < 0:
                pieces = [(max(u, i), min(w, j)) for i, j in ((u, gap[0]), (gap[1], w)) if min(w, j) - max(u, i) > .01]
            for i, j in pieces:
                rail(f, (i, q * half(i), floor(i)), (j, q * half(j), floor(j)), (0, q), far)


def ribs(f, places, skip=()):
    for u in places:
        h, z = half(u), floor(u)
        for q in (-1, 1):
            f.hexa("steel", [(u + d, q * v, z + y) for d in (-.05, .05)
                             for v, y in ((1.1, -.62), (h + .16, -.3), (h + .16, -.17), (1.1, -.13))])
            if (q, u) not in skip:
                f.bar("steel", (u, q * (h + .14), z - .27), (u, q * (h - .17), z + 1.08), .06, 4)


def hump(f, u, far):
    """The white top of the spine between two masts. u is the mast at its south end."""
    d = [1.5, 2.6, 4.7, 12.75, 20.8, 22.9, 24]
    w = [.15, .42, .8, .85, .8, .42, .15]
    t = [.05, .3, .48, .55, .48, .3, .05]
    if far:
        d, w, t = d[::2], w[::2], t[::2]
    f.loft("white", [[(u - a, -b, floor(u - a) - .1), (u - a, b, floor(u - a) - .1), (u - a, b, floor(u - a) + .02),
                      (u - a, 0, floor(u - a) + c), (u - a, -b, floor(u - a) + .02)] for a, b, c in zip(d, w, t)])
    if not far:
        for q in (-1, 1):
            f.loft("timber", [[(u - a, q * (b + i), floor(u - a) + j) for i, j in ((-.02, -.05), (.14, -.05), (.14, .07), (-.02, .07))]
                              for a, b in zip(d, w)])


def mast(f, u, top, r, far):
    z = floor(u)
    if far:
        k = max(.25, r * .82)
        f.box("white", (u - k, u + k), (-k, k), (z - .2, top - .2), (0,))
        return
    f.turned("white", u, 0, [(r * .95, z + .3), (r, z + (top - z) * .35), (r * .66, top - 1.5), (r * .66, top - .9)])
    f.turned("steel", u, 0, [(r * .66 + .14, top - 1.35), (r * .66 + .16, top - 1), (r * .66 + .1, top - .7)], 8)
    f.turned("white", u, 0, [(r * .66 + .04, top - .75), (r * .66 + .08, top - .45), (.07, top), (.05, top + .7)], 8)
    f.hexa("white", [(u + a * x, b * y, h) for x, y, h in ((.55, .82, z - .05), (.36, .45, z + .42))
                     for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0,))
    f.box("steel", (u - .16, u + .16), (-half(u), half(u)), (z - .08, z + .03), (0,))


def tip(u):
    """Where the stays meet the arm beside a mast: distance from the middle, and height."""
    return (TIP, TIP_Z) if abs(u) > 60 else (3.36, floor(u) - .15)


def arms(f, u, far):
    end, z = tip(u)
    big = abs(u) > 60
    y, t = floor(u), .2 if big else .14
    root = y - (.88 if big else .72)
    for q in (-1, 1):
        if far:
            if big:
                f.box("steel", (u - .3, u + .3), (q * .8, q * (end + .1)), (root, z + .04))
            continue
        knee = 1.95 if big else 1.3
        for (a, a0, a1), (b, b0, b1) in (((.8, root, y - .14), (knee, root, y - .14)), ((knee, root, y - .14), (end, z - .16, z + .1))):
            f.hexa("steel", [(u + d, q * v, h) for d in (-t, t) for v, h in ((a, a0), (b, b0), (b, b1), (a, a1))])
        f.box("dark", (u - t - .1, u + t + .1), (q * (end - .1), q * (end + .14)), (z - .2, z + .2))
        # A small caged platform outside the railing.
        v0, v1 = half(u) + .08, half(u) + .62
        for a, b in ((-.62, -.56), (.56, .62)):
            f.box("panel", (u + a, u + b), (q * v0, q * v1), (y - .1, y + .95), (0,))
        f.box("panel", (u - .56, u + .56), (q * (v1 - .06), q * v1), (y - .1, y + .95), (0,))
        f.box("steel", (u - .66, u + .66), (q * (v1 - .1), q * (v1 + .03)), (y + .95, y + 1.05))


def stay(f, a, b, far):
    if far:
        # Lean the thick band out over the railing, so that it leaves headroom on the floor.
        a, b = np.array(a, float), np.array(b, float)
        if b[1]:
            z = floor(b[0])
            over = a + (b - a) * (a[2] - z - 2.55) / (a[2] - b[2])
            over[1] = np.sign(b[1]) * max(3.12, abs(over[1]))
            b = a + (over - a) * (a[2] - z - .9) / (a[2] - over[2])
        f.bar("cable", a, b, .29)
    else:
        rods(f, a, b)


def middle(m, far):
    f = Frame(m)
    n = 4 if far else 30
    deck(f, np.linspace(-LAST, LAST, n + 1), far)
    places = [(q * u, top, r) for u, top, r in MASTS for q in (-1, 1)]
    if not far:
        ribs(f, [-LAST + k * RIB for k in range(61) if k % 12])
    for k in range(5):
        hump(f, LAST - k * BAY, far)
    for u, top, r in places:
        mast(f, u, top, r, far)
        arms(f, u, far)
        for other in (u - BAY, u + BAY):
            if abs(other) < 64:
                v, z = tip(other)
                for q in (-1, 1):
                    stay(f, (u + np.sign(other - u) * r, 0, top - .8), (other, q * v, z), far)
    if not far:
        line = sorted(u for u, *_ in places)
        for a, b in zip(line, line[1:]):
            for q in (-1, 1):
                f.bar("steel", (a, q * tip(a)[0], tip(a)[1]), (b, q * tip(b)[0], tip(b)[1]), .065)


def canopy(f, u, z, far, base):
    """A roof folded like a butterfly on two posts. z is its ridges."""
    if far:
        return f.box("steel", u, (-2.2, 2.2), (z - .55, z - .02))
    fold = [(-2.25, z - .36), (-1.72, z), (0, z - .47), (1.72, z), (2.25, z - .36)]
    for (a, h), (b, k) in zip(fold, fold[1:]):
        f.hexa("steel", [(w, v, y + d) for d in (-.1, 0) for w, v, y in ((u[0], a, h), (u[1], a, h), (u[1], b, k), (u[0], b, k))])
    f.box("steel", (u[0] + .3, u[1] - .1), (-.12, .12), (z - .75, z - .5))
    for w in (u[0] + 1.6, u[1] - 1.6):
        f.bar("steel", (w, 0, base), (w, 0, z - .6), .1, 6)


def walls(f, name, low, high, far):
    """The tower's side next to the bridge, with its two doors."""
    v = V0, V0 - WALL
    for u in ((U0, DOOR[0]), (DOOR[1], U1)):
        f.box(name, u, v, (FOOT, TOP))
    for z in ((FOOT, low), (low + 2.6, high), (high + 2.65, TOP)):
        f.box(name, DOOR, v, z, (3, 5))


def tower(f, low, far):
    """The stair tower. low is the height of the walkway at its foot."""
    rise = (DECK - low) / FLIGHTS
    inside = (V0 - WALL, V1 + WALL)
    f.box("concrete", (U0 - .2, U1 + 1.9), (V0 + .1, V1 - .2), (SEABED, FOOT))
    # Everything under the first landing is closed.
    f.box("concrete", (U0 + WALL, U1 - WALL), inside, (FOOT, low), (0, 2, 3, 4, 5))
    for k in range(FLIGHTS):
        lane = LANES[k % 2]
        a, b = (DOOR[0], INNER) if k % 2 == 0 else (INNER, DOOR[0])
        z = low + k * rise
        slab = lambda w, y0, y1: [(u, v, y + d) for d in (-w, 0) for u, v, y in ((a, lane[0], y0), (b, lane[0], y1), (b, lane[1], y1), (a, lane[1], y0))]
        if far:
            f.hexa("tower", slab(.2, z, z + rise), (3, 5))
        else:
            f.hexa("tower", slab(.12, z - .24, z + rise - .24))
            n = 10
            for i in range(n):
                u = a + (b - a) * np.array([i, i + 1]) / n
                f.box("panel", u, lane, (z + rise * i / n - .1, z + rise * (i + .75) / n))
        # The landing that this flight reaches.
        u = (U0 + WALL, INNER) if k % 2 == 0 else (DOOR[0], U1 - WALL)
        f.box("tower", u, inside, (z + rise - .2, z + rise), (2, 4, 5 if k % 2 == 0 else 3))
        if not far:
            edge = LANES[k % 2][1] + .06 if k % 2 == 0 else LANES[k % 2][0] - .06
            f.hexa("panel", [(u, v, y + d) for d in (.12, 1.05) for u, v, y in
                             ((a, edge, z), (b, edge, z + rise), (b, edge + .05, z + rise), (a, edge + .05, z))])
    # The wall between the flights, and the one that closes the last landing.
    if far:
        f.box("tower", (INNER, DOOR[0]), (LANES[0][1], LANES[1][0]), (low, DECK + 1.1))
    f.box("panel", (DOOR[0] - WALL, DOOR[0]), LANES[0], (DECK - .2, DECK + 1.1))
    if far:
        walls(f, "panel", low, DECK, far)
        f.box("panel", (U0, U1), (V1, V1 + WALL), (FOOT, TOP))
        f.box("panel", (U0, U0 + WALL), inside, (FOOT, TOP))
        f.box("tower", (U1 - WALL, U1), inside, (FOOT, TOP))
        f.box("tower", (U0, U1), (V0, V1), (TOP - .2, TOP + .05))
        return
    # Three sides have 21 rows of pierced plates, with a gap over each row.
    rows = 21
    step = (TOP - FOOT) / rows
    for k in range(rows):
        z = FOOT + k * step, FOOT + (k + 1) * step - .1
        f.box("panel", (U0, U1), (V1, V1 + .07), z)
        f.box("panel", (U0, U0 + .07), (V0 - .07, V1 + .07), z)
        shut = [low <= z[0] + .5 and z[0] < low + 2.5, DECK - .4 <= z[0] and z[0] < DECK + 2.4]
        for u in ((U0, DOOR[0]), (DOOR[1], U1)) if any(shut) else ((U0, U1),):
            f.box("panel", u, (V0 - .07, V0), z)
    for u in np.linspace(U0, U1, 5):
        for v in (V0 + .05, V1 - .05):
            if v < V0 or u < DOOR[0] or u > DOOR[1]:
                f.box("tower", (u - .05, u + .05), (v - .05, v + .05), (FOOT, TOP))
    f.box("tower", (U0 - .04, U0 + .06), (-7.06, -6.94), (FOOT, TOP))
    for u in DOOR:
        f.box("tower", (u - .08, u + .08), (V0 - .1, V0 + .1), (FOOT, TOP))
    f.box("tower", (U1 - .1, U1), (V0, V1), (FOOT, TOP))
    for z in np.arange(FOOT + 1.2, TOP - .3, 1.27):
        f.box("dark", (U1 - .02, U1 + .025), (V0 - .02, V1 + .02), (z, z + .05))
    # The doors of the lifts, at the top and at the foot.
    for v in ((-5.35, -6.45), (-7.4, -8.6)):
        for z in (low, DECK):
            f.box("panel", (U1, U1 + .04), v, (z, z + 2.7))
    f.box("tower", (U0 - .1, U1 + .1), (V0 + .12, V1 - .12), (TOP - .06, TOP + .12))


def lifts(f, cabins, far):
    """A rack with a cabin that climbs on each side of it, both on the outside of the tower."""
    a, b, c, d = U1 + .3, U1 + 1.05, -6.57, -7.3
    if far:
        f.box("tower", (U1, b), (c, d), (FOOT, 21.3), (0,))
    else:
        for u in (a, b):
            for v in (c, d):
                f.box("dark", (u - .05, u + .05), (v - .05, v + .05), (FOOT, 21.4), (0,))
        levels = np.linspace(FOOT, 21.35, 18)
        corner = [(a, c), (b, c), (b, d), (a, d)]
        for k, z in enumerate(levels):
            for i in range(4):
                f.bar("dark", (*corner[i], z), (*corner[(i + 1) % 4], z), .055)
            if k:
                for i in (0, 1, 2):
                    f.bar("dark", (*corner[i], levels[k - 1]), (*corner[(i + 1) % 4], z), .055)
        f.box("dark", (U1, a), (-6.75, -7.1), (FOOT, 20))
    for (v0, v1), z in zip(((-5.02, -6.45), (-7.4, -8.83)), cabins):
        u0, u1 = U1 + .05, U1 + 1.65
        if far:
            f.box("panel", (U1, u1), (v0, v1), (z, z + 3.75))
            continue
        f.box("panel", (u0, u1), (v0, v1), (z + 2.75, z + 3.75))
        f.box("panel", (u0, u1), (v0, v1), (z, z + .2))
        f.box("glass", (u0 + .05, u1 - .06), (v0 - .06, v1 + .06), (z + .2, z + 2.75), (0, 1))
        for v in (v0 - .05, v1 + .05):
            f.box("panel", (u1 - .1, u1), (v - .05, v + .05), (z + .2, z + 2.75), (0, 1))
        f.box("panel", (u1 - .08, u1), (v0, v1), (z + 1.35, z + 1.45))


def bridge_to(f, near, z, far):
    """The short way from a walkway at near to the door of the tower."""
    f.box("steel", (DOOR[0] - (0 if far else .15), DOOR[1] + (0 if far else .15)), (near + .06, V0 if far else V0 - WALL), (z - .35, z - .01))
    for u, q in zip(DOOR, (-1, 1)):
        rail(f, (u + q * .1, near, z), (u + q * .1, V0, z), (q, 0), far, 0 if far else 2)


def nose(f, far):
    """The spine runs on past the floor to the ties."""
    rows = [(END - .1, 1.15, .85, DECK - .1, 14.6), (81.6, .8, .66, 15.58, 14.58), (NOSE, .33, .38, 15.6, 14.92)]
    if far:
        f.loft("steel", [[(u, -a, t), (u, a, t), (u, b, z), (u, -b, z)] for u, a, b, t, z in rows])
        return
    for q in (-1, 1):
        f.loft("steel", [[(u, q * .05, t), (u, q * a, t), (u, q * (a + .02), t - .25), (u, q * (b - .04), t - .32), (u, q * b, z), (u, q * .05, z)]
                         for u, a, b, t, z in rows])
    f.loft("dark", [[(u, -.06, t - .02), (u, .06, t - .02), (u, .06, z + .15), (u, -.06, z + .15)] for u, a, b, t, z in rows])
    f.hexa("white", [(u, q * v, z) for u, w in ((NOSE - .05, 0), (NOSE + .12, .03)) for v, q, z in
                     ((.4 - w, -1, 14.88), (.4 - w, 1, 14.88), (.34 - w, 1, 15.64), (.34 - w, -1, 15.64))])


def end(m, turn, quay, walk, reach, cabins, far):
    """One end, from the last mast to the quay. walk is the height of the walkway at the foot of the tower.
    reach is where it runs into the bank."""
    f = Frame(m, turn)
    low, bank = walk + .05 - DATUM, quay + .05 - DATUM
    ground = low if turn < 0 else bank                  # under the column of the ties
    deck(f, [LAST, 68, END] if far else [LAST, 68, 72.25, END], far, DOOR)
    if not far:
        ribs(f, [LAST + k * RIB for k in range(1, 7)], [(-1, LAST + 4 * RIB)])
    canopy(f, (68.3, 76.2), 18.7, far, DECK)
    # The screen at the end of the floor.
    if far:
        f.box("panel", (END - .1, END + .4), (-2.2, 2.2), (DECK - .3, 17.4))
    else:
        for z in ((DECK + .1, DECK + .95), (DECK + 1, 17.42)):
            f.box("panel", (END, END + .06), (-1.45, 1.45), z)
            for q in (-1, 1):
                f.hexa("panel", [(u, q * v, h) for h in z for u, v in ((END, 1.45), (END - .5, 1.95), (END - .45, 2), (END + .06, 1.48))])
                f.box("panel", (END - 1.6, END - .5), (q * 1.92, q * 1.98), z)
        for v in (-1.45, 0, 1.45):
            f.bar("steel", (END + .03, v, DECK), (END + .03, v, 17.5), .06, 4)
    nose(f, far)
    top, r = MASTS[-1][1:]
    if far:
        stay(f, (LAST + r, 0, top - .8), (NOSE - .2, 0, 15.5), far)
        f.box("tower", (NOSE - .25, NOSE + .25), (-.25, .25), (5.2, 15))
        f.turned("tower", NOSE, 0, [(.42, ground - 1.5), (.42, 5.5)], 6)
    else:
        for q in (-1, 1):
            for d in (0, .28):
                f.bar("steel", (LAST + r, q * .12, top - .6 - d), (NOSE - .05 - d, q * .16, 15.6), .065)
                f.bar("steel", (NOSE - .28 + d * 1.6, q * .15, 5.9), (NOSE - .3 + d * 1.6, q * .15, 15), .065)
            v, z = tip(LAST)
            f.bar("steel", (LAST, q * v, z), (NOSE - .3, q * .3, 15.35), .065)
            # Ties from the nose to the feet of the legs, and from the mast and the feet to the arms.
            rods(f, (NOSE - .9, q * .2, 14.95), (LAST + .3, q * 3.95, 1.5), .11)
            rods(f, (LAST + .1, q * r, top - .9), (LAST + .1, q * v, z), .1)
            for d in (-.16, .16):
                f.bar("steel", (LAST + d, q * v, z), (LAST + d, q * (v + .02), 1.2), .065)
        f.turned("panel", NOSE, 0, [(.37, ground + .75), (.37, 4.95)], 12)
        f.turned("white", NOSE, 0, [(.36, ground - 1.5), (.36, ground + .75)], 12)
        for z in (4.95, 5.3):
            f.turned("white", NOSE, 0, [(.45, z), (.45, z + .16)], 12)
        f.turned("dark", NOSE, 0, [(.4, 5.1), (.4, 5.32)], 10)
        f.hexa("white", [(NOSE + a * w, b * w, z) for w, z in ((.36, 5.46), (.17, 6)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    # Legs and their feet.
    for q in (-1, 1):
        a, b = np.array([LAST, q * 1.9, 14.85]), np.array([LAST, q * 4.08, 1.6])
        if far:
            f.bar("white", a, b, .3, 4, True)
        else:
            c = a + (b - a) * .55
            f.bar("white", a, c, .2, 10, r1=.27)
            f.bar("white", c, b, .27, 10, r1=.15)
        f.turned("concrete", LAST, q * 4.1, [(1.9, SEABED), (1.85, -.3), (.34, 1.7)], 6 if far else 14)
    tower(f, low, far)
    lifts(f, cabins, far)
    bridge_to(f, -half(73.4), DECK, far)
    # The walkway at the foot of the tower.
    level = lambda u: np.interp(u, (77, reach - 1), (low, bank))
    stops = [68, 77, reach - 1, reach] if turn < 0 else [68, reach]
    if turn > 0:
        level = lambda u: low
    f.loft("timber", [[(u, PIER[0], level(u)), (u, PIER[1], level(u)), (u, PIER[1], level(u) - (.4 if far else .12)),
                       (u, PIER[0], level(u) - (.4 if far else .12))] for u in stops])
    if not far:
        for v in (PIER[0] + .5, 1.5, PIER[1] - .5):
            f.loft("steel", [[(u, v + a, level(u) + d) for a, d in ((-.12, -.1), (.12, -.1), (.12, -.5), (-.12, -.5))]
                             for u in (68.1, *stops[1:-1], reach - .1)])
    edge = reach - 1
    for q, v in zip((-1, 1), PIER):
        for a, b in ((68, DOOR[0]), (DOOR[1], 77), (77, edge)) if q < 0 else ((68, 77), (77, edge)):
            b = min(b, edge)
            if b - a > .3:
                rail(f, (a, v, level(a)), (b, v, level(b)), (0, q), far, 0 if far else round((b - a) / 2.15), .3)
    rail(f, (68, PIER[0], low), (68, PIER[1], low), (-1, 0), far, 0 if far else 3)
    bridge_to(f, PIER[0], low, far)
    canopy(f, (68.4, 76.8 if turn < 0 else 75), 4.65, far, low)
    blocks = [(69, 75.5)] + [(a, a + 11) for a in range(82, int(reach) - 11, 18)]
    for a, b in blocks:
        f.box("concrete", (a, b), (PIER[0] + .6, PIER[1] - .5), (SEABED, min(low, bank) - .45), (0, 1) if far else (0,))


def build(far):
    materials = dict(MATERIALS)
    if far:
        # From far away two thin rods are paler than one thick one.
        materials.pop("glass"); materials.pop("dark")
        materials["cable"] = (0xA9B1B8, 0, .7)
    m = Model(materials)
    middle(m, far)
    end(m, 1, SOUTH_QUAY, SOUTH_QUAY, 75.2, (12.9, 1.4), far)
    end(m, -1, NORTH_QUAY, NORTH_WALK, 129.8, (1.4, 1.4), far)
    if not far:
        f = Frame(m, -1)
        low = min(NORTH_QUAY, NORTH_WALK) + .05 - DATUM
        for u in (82, 99.5, 114):
            f.bar("tower", (u, .75, low), (u, .75, low + 1), .1, 6, True)
            f.bar("tower", (u, .75, low + 1), (u, .75, low + 4.1), .06, 5)
            f.turned("panel", u, .75, [(.3, low + 4.3), (.3, low + 4.65)], 10)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build(False).save(here / "royal-victoria-dock-bridge.glb")
    build(True).save(here / "royal-victoria-dock-bridge-far.glb")
