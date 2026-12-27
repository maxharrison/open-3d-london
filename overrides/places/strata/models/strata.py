"""Strata SE1: a tower with a curved plan, white and dark panels in upright bands, and a sloping top with three round
openings that hold wind turbines.

OSM gives the plan, which is the same on both sides of an axis from the hollow south wall to the notch in the north.
The photo from the Monument, taken from 2 km away and almost level, gives the heights and the bands. The survey agrees
with it at the south rim. The photo of the turbines gives the south wall."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

WHITE, SILVER, DARK, ROOF = "white", "silver", "dark", "roof"
GLASS, PALE, BLACK, ORANGE = "glass", "glass:pale", "glass:black", "orange"
MATERIALS = {WHITE: (0xE3E5E7, .1, .45), SILVER: (0xA9A8A3, .3, .5), DARK: (0x48484E, .2, .5), ROOF: (0x2A2E35, .3, .5),
             GLASS: (0x5E8380, .4, .1), PALE: (0x9DB8A4, .2, .2), BLACK: (0x1A212A, .4, .12), ORANGE: (0xD0492B, 0, .6)}

# The plan has its own axes: u to the east along the south wall, v to the north along the axis. Both in metres.
ORIGIN, U, V = np.array([-2.18, -12.185]), np.array([.9806, -.1961]), np.array([.1961, .9806])
# One flank from OSM, the mean of the two sides, from the south corner to the notch.
FLANK = np.array([(17.65, 0), (17.86, 3.2), (17.62, 6.9), (17.12, 10.6), (16.2, 13.4), (15.1, 16.4), (14, 18.9), (12.7, 21.4),
                  (11.4, 23.4), (9.8, 25.4), (8.1, 27.2), (6.4, 28.7), (4.3, 30.4), (2, 32.2)])
WEST = 15.6                             # half the width of the south wall
NOTCH = 1.9, 29.9                       # half the width of the notch, and where its back wall stands
FLOOR = 3.07
LEVELS = 130.4 - FLOOR * np.arange(41)[::-1]     # floor lines, the last one is under the openings
HIGHER = np.append(LEVELS, 130.4 + FLOOR * np.arange(1, 5))     # on the flanks they go on beside the roof
FOOT, LIP, SILL = -3, 5.7, 6.4          # the lower edge of the white skin and its first solid row
OPENINGS = [(-10.1, 137.75), (0, 136.1), (10.1, 137.75)]
RADIUS = 4.6
SPLIT = 12.7                            # along a flank, where the white skin drops to a lower top

# Distances along a flank. Windows and white bands from the photo from the Monument and the one from below.
WINDOWS = [(2, 3.3), (5.6, 6.9), (9.2, 10.9), (14.3, 16.3), (18.4, 20.4), (22.8, 24.5), (28, 29.9), (33.9, 35)]
BANDS = [(.85, 1.8), (3.8, 5.2), (7.4, 8.8), (11.3, 12.6), (13, 14.1), (16.8, 18.1), (20.9, 22.4), (25, 27.4), (30.2, 33.3), (35.1, 99)]
STEADY = 0, 3, 4, 9                     # the bands that do not step to the side
# White panels of the south wall, floor by floor from the top, as a share of its width. Read from the photo from behind.
DASHES = [(.2, .28, .35, .59, .72), (.33, .4, .59, .77), (.34, .5, .66), (.2, .32, .5, .66, .85),
          (), (.33, .4, .57, .63, .88), (.27, .47, .74, .88), (.2, .34, .41, .57, .63), (.42, .58, .63, .8), (.27, .58, .8),
          (.27, .52, .63, .91), (.18, .53, .74, .91), (.33, .4, .63, .74), (.35, .41, .57, .63, .8),
          (), (.2, .28, .45, .57, .69, .87), (.19, .27, .45, .57, .69, .87), (.2, .36, .41, .59, .64, .87), (.35, .41, .59, .64, .8),
          (.2, .28, .47, .6, .74, .92), (.2, .36, .42, .6, .66, .92), (.36, .42, .6, .65, .84), (.27, .41, .6, .66, .83),
          (.28, .47, .61, .75, .95), (.2, .28, .47, .55, .76, .95), (.2, .37, .43, .62, .76, .95), (.36, .43, .62, .68, .85), ()]
GROUPS = [(0, 4), (5, 14), (15, 27), (28, 39)]      # floors from the top that share a white frame

LENGTH = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(FLANK, axis=0), axis=1))])


def at(u, v, h):
    p = ORIGIN + u * U + v * V
    return np.array([p[0], h, -p[1]])


def smooth(q):
    return np.array([np.interp(q, LENGTH, FLANK[:, k]) for k in (0, 1)])


def flank(q, out=0, side=1):
    """A point of the plan, q metres along a flank. out moves it off the wall."""
    p = np.mean([smooth(np.clip(q + d, 0, LENGTH[-1])) for d in (-.6, 0, .6)], axis=0) if .6 < q < LENGTH[-1] - .6 else smooth(q)
    d = smooth(min(q + .8, LENGTH[-1])) - smooth(max(q - .8, 0))
    p = p + np.array([d[1], -d[0]]) / np.linalg.norm(d) * out
    return p * (side, 1)


def south(u):
    """How far the hollow south wall lies behind the line between its corners."""
    return 2.4 - 1.8 * (u / WEST) ** 2


def roof(u, v):
    return 142.4 - 1.014 * (v - 2.4) + 2 * (u / WEST) ** 2


def roof_v(u, h):
    return 2.4 + (142.4 + 2 * (u / WEST) ** 2 - h) / 1.014


def upper(q):
    """The top of the outer skin."""
    return np.interp(flank(q)[1], [0, 12.6, 32], [142.4, 128.1, 106.8])


def lower(q):
    """The top of the white part."""
    return upper(q) if q < SPLIT else np.interp(flank(q)[1], [12.6, 32], [108.8, 88.6])


def face(m, name, points, out):
    """A flat polygon that looks towards out, which is in the axes of the plan (u, v, height)."""
    p = [at(*q) for q in points]
    n = sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(p) - 1))
    want = np.array([*(out[0] * U + out[1] * V), out[2]])[[0, 2, 1]] * [1, 1, -1]
    if n @ want < 0:
        p = p[::-1]
    m.add(name, [[p[0], p[k], p[k + 1]] for k in range(1, len(p) - 1)])


def cut(points, line, below):
    """Keep the part of a polygon of (q, h) below or above the straight line between two points."""
    (a, ha), (b, hb) = line
    side = lambda p: (ha + (hb - ha) * (p[0] - a) / (b - a) - p[1]) * (1 if below else -1)
    out = []
    for p, r in zip(points, points[1:] + points[:1]):
        x, y = side(p), side(r)
        if x >= 0:
            out.append(p)
        if x * y < 0:
            t = x / (x - y)
            out.append((p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t))
    return out


def panel(m, name, side, q0, q1, h0, h1, out=0, top=None, bottom=None, step=1.7):
    """A piece of a flank. top and bottom give a sloping edge."""
    q1 = min(q1, LENGTH[-1])
    if q1 - q0 < .05:
        return
    n = max(1, int(np.ceil((q1 - q0) / step)))
    qs = np.linspace(q0, q1, n + 1)
    for a, b in zip(qs, qs[1:]):
        p = [(a, h0), (b, h0), (b, h1), (a, h1)]
        if top and p:
            p = cut(p, ((a, top(a)), (b, top(b))), True)
        if bottom and p:
            p = cut(p, ((a, bottom(a)), (b, bottom(b))), False)
        if len(p) > 2:
            pa, pb = flank(a, out, side), flank(b, out, side)
            d = (pb - pa) * side
            on = lambda q: pa + (pb - pa) * (q - a) / (b - a)
            face(m, name, [(*on(q), h) for q, h in p], (d[1], -d[0], 0))


def slope(m, name, side, q0, q1, line, a, b, out, step=1.7):
    """A strip along a sloping edge. a and b are (out, up from the line)."""
    q1 = min(q1, LENGTH[-1])
    qs = np.linspace(q0, q1, max(1, int(np.ceil((q1 - q0) / step))) + 1)
    for q, r in zip(qs, qs[1:]):
        n = flank((q + r) / 2, 1, side) - flank((q + r) / 2, 0, side)
        face(m, name, [(*flank(q, a[0], side), line(q) + a[1]), (*flank(r, a[0], side), line(r) + a[1]),
                       (*flank(r, b[0], side), line(r) + b[1]), (*flank(q, b[0], side), line(q) + b[1])],
             (n[0] * out[0], n[1] * out[0], out[1]))


def bands(rng):
    """The white bands of two floors. Most of them step to the side, up to half a metre at a time."""
    shift = {k: [0, 0] for k in range(len(BANDS))}
    while True:
        yield [(a + shift[k][0], b + shift[k][1]) for k, (a, b) in enumerate(BANDS)]
        for k in shift:
            if k not in STEADY and rng.random() < .8:
                for e in (0, 1):
                    if rng.random() < .7:
                        shift[k][e] = float(np.clip(shift[k][e] + rng.choice([-.5, .5]), -.5, .5))


def border(q):
    return lower(q) - .75


def flanks(m):
    rng = np.random.default_rng(4)
    for side in (1, -1):
        rows = bands(rng)
        floors = [SILL, *HIGHER[HIGHER > SILL + 1]]
        for j in range(0, len(floors) - 1, 2):
            low, high = floors[j], floors[min(j + 2, len(floors) - 1)]
            white = next(rows)
            for a, b in white:
                panel(m, WHITE, side, a, b, low, high, top=border)
                for q in (a, b):        # the sides of the panels
                    h = min(high, border(min(q, 36)))
                    if h > low and 0 < q < LENGTH[-1] - .5:
                        p, r, t = flank(q, 0, side), flank(q, -.18, side), flank(q + (.1 if q == b else -.1), 0, side)
                        face(m, WHITE, [(*p, low), (*r, low), (*r, h), (*p, h)], (*(t - p), 0))
            ends = [.7, *sum(([a, min(b, LENGTH[-1])] for a, b in white), [])]
            for a, b in zip(ends[::2], ends[1::2]):     # dark panels and windows between the white bands
                spots = sorted({a, b, *(q for w in WINDOWS for q in w if a < q < b)})
                for c, d in zip(spots, spots[1:]):
                    lit = any(w[0] <= (c + d) / 2 <= w[1] for w in WINDOWS)
                    if not lit:
                        panel(m, DARK, side, c, d, low, high, -.18, border)
                        continue
                    for h0, h1 in zip(floors[j:j + 2], floors[j + 1:j + 3]):
                        panel(m, DARK, side, c, d, h0, h0 + .5, -.18, border)
                        panel(m, rng.choice([GLASS, PALE, BLACK], p=[.62, .2, .18]), side, c, d, h0 + .5, h1, -.18, border)
            for a, b in WINDOWS:        # the line between the two panes
                q = a + (b - a) * .35
                if not any(c - .2 < q < d + .2 for c, d in white):
                    panel(m, ROOF, side, q - .05, q + .05, low, high, -.14, border)
            for h in floors[j:j + 2]:   # the joints between the panels
                for a, b in white:
                    if h > SILL and h < border(min(b, 36)) - .3:
                        panel(m, SILVER, side, a, b, h - .05, h + .05, .03)
        dark_part(m, side, rng)
        panel(m, WHITE, side, .85, 99, LIP, SILL)
        for a, b in ((.85, SPLIT - .05), (SPLIT, 99)):
            n = 9 if a < 5 else 16
            slope(m, WHITE, side, a, b, border, (0, 0), (0, .75), (1, 0), 24 / n)
            slope(m, WHITE, side, a, b, lower, (0, 0), (-.6, 0), (0, 1), 24 / n)
        corner(m, side)


def dark_part(m, side, rng):
    """Above the white part, the wall is dark and stands back. Above that, a glass strip reaches up to the roof."""
    for low, high in zip(LEVELS, LEVELS[1:]):
        if high < 88:
            continue
        for a, b in zip([SPLIT, *(w[1] for w in WINDOWS[3:])], [w[0] for w in WINDOWS[3:]] + [99]):
            wide = (min(b, LENGTH[-1]) - a) * .3
            panel(m, DARK, side, a + wide, b, low, high, -.5, upper, lower)
            panel(m, ROOF, side, a, a + wide, low, high, -.5, upper, lower)
        for a, b in WINDOWS[3:]:
            panel(m, DARK, side, a, b, low, low + .5, -.5, upper, lower)
            panel(m, rng.choice([GLASS, PALE, BLACK], p=[.5, .15, .35]), side, a, b, low + .5, high, -.5, upper, lower)
    slope(m, SILVER, side, SPLIT, 99, upper, (-.46, -.25), (-.46, 0), (1, 0))
    slope(m, ROOF, side, 1.2, 99, upper, (0, 0), (-2, 0), (0, 1))
    a, b = flank(SPLIT, 0, side), flank(SPLIT, -.6, side)
    face(m, WHITE, [(*a, lower(SPLIT + .01)), (*b, lower(SPLIT + .01)), (*b, upper(SPLIT)), (*a, upper(SPLIT))], (0, 1, 0))
    top_strip(m, side, np.linspace(.6, 31.2, 19), True)


def edge(v):
    """The edge of the roof. It stands back from the outer skin, less towards the north."""
    q = np.interp(v, FLANK[:, 1], LENGTH)
    p = flank(q, -(1.7 - .035 * v))
    return max(p[0], 2.1) if v > 28 else p[0]


def top_strip(m, side, vs, full):
    """The glass wall between the outer skin and the roof."""
    for k, (a, b) in enumerate(zip(vs, vs[1:])):
        p = [(edge(v) * side, v) for v in (a, b)]
        low = [upper(np.interp(v, FLANK[:, 1], LENGTH)) - 1 for v in (a, b)]
        top = [roof(edge(v), v) for v in (a, b)]
        out = ((b - a) * side, p[0][0] * side - p[1][0] * side, 0)
        face(m, BLACK if full and k % 3 == 1 else DARK, [(*p[0], low[0]), (*p[1], low[1]), (*p[1], top[1]), (*p[0], top[0])], out)
        if full:
            grow = .06 * side
            face(m, SILVER, [(p[0][0] + grow, a, top[0] - .3), (p[1][0] + grow, b, top[1] - .3), (p[1][0] + grow, b, top[1]), (p[0][0] + grow, a, top[0])], out)
            if k:
                face(m, SILVER, [(p[0][0] + grow, a - .06, low[0]), (p[0][0] + grow, a + .06, low[0]), (p[0][0] + grow, a + .06, top[0]), (p[0][0] + grow, a - .06, top[0])], out)


def box(m, name, u0, u1, v0, v1, h0, h1, skip=()):
    m.hexa(name, [at(u, v, h) for h in (h0, h1) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], skip)


def corner(m, side):
    """The south corner: a silver fin with an orange tip, and a black slot between it and the south wall."""
    x = lambda a, b: sorted((a * side, b * side))
    box(m, SILVER, *x(17.35, 17.72), -.05, .85, FOOT, 143)
    ring = (17.4, .05), (17.72, .05), (17.72, .8), (17.4, .8)
    m.hexa(ORANGE, [at(u * side, v, h - k * (17.72 - u)) for h, k in ((143, 0), (148, 2.5)) for u, v in ring])
    face(m, ROOF, [(WEST * side, 1.3, FOOT), (17.4 * side, 1.3, FOOT), (17.4 * side, 1.3, 141.6), (WEST * side, 1.3, 141.6)], (0, -1, 0))
    end = roof(WEST, .6)
    face(m, WHITE, [(WEST * side, .55, FOOT), (WEST * side, 1.35, FOOT), (WEST * side, 1.35, end - .8), (WEST * side, .55, end)], (side, 0, 0))


def notch(m):
    """The narrow notch in the north, all dark glass, from the door to the roof."""
    half, back = NOTCH
    end = edge(31.2)
    tip = roof(end, 31.2)
    for side in (1, -1):
        face(m, DARK, [(half * side, back, FOOT), (half * side, 32.2, FOOT), (half * side, 32.2, 88.6), (half * side, 32.2, 106.8), (half * side, back, 107)], (-side, 0, 0))
        x = (half - .03) * side
        face(m, WHITE, [(x, 31.9, LIP), (x, 32.2, LIP), (x, 32.2, 88.6), (x, 31.9, 88.6)], (-side, 0, 0))
        face(m, ROOF, [(end * side, 31.2, 106.3), (half * side, back, 106.3), (half * side, back, tip + 1), (end * side, 31.2, tip)], (0, 1, 0))
    face(m, BLACK, [(-half, back, FOOT), (half, back, FOOT), (half, back, tip + 1), (-half, back, tip + 1)], (0, 1, 0))
    for h in LEVELS[(LEVELS > LIP) & (LEVELS < 112)]:
        face(m, ROOF, [(-half, back + .05, h - .12), (half, back + .05, h - .12), (half, back + .05, h + .12), (-half, back + .05, h + .12)], (0, 1, 0))
    for u in (-.6, .6):
        face(m, ROOF, [(u - .06, back + .06, 6), (u + .06, back + .06, 6), (u + .06, back + .06, 111), (u - .06, back + .06, 111)], (0, 1, 0))


def rings(sides):
    t = np.arange(sides) * 2 * np.pi / sides
    return [s.Polygon([(u + RADIUS * np.cos(a), h + RADIUS * np.sin(a)) for a in t]) for u, h in OPENINGS]


def sheet(m, name, shape, lift, out, step):
    """A curved sheet with holes, drawn in u and h. lift gives v."""
    u0, _, u1, _ = shape.bounds
    cuts = np.linspace(u0, u1, max(1, round((u1 - u0) / step)) + 1)
    for a, b in zip(cuts, cuts[1:]):
        for t in s.get_parts(s.constrained_delaunay_triangles(shape.intersection(s.box(a, 0, b, 300)))):
            if t.area > 1e-6:
                face(m, name, [(u, lift(u, h), h) for u, h in list(t.exterior.coords)[:3]], out)


def top(m, sides=32, step=1.3, vs=np.linspace(.6, 31.2, 25)):
    """The south wall above the last floor, the sloping roof and the ducts of the three openings."""
    holes = s.union_all(rings(sides))
    us = np.linspace(-WEST, WEST, 25 if sides > 20 else 13)
    rim = lambda u: roof(u, south(u))
    wall = s.Polygon([(-WEST, LEVELS[-1]), (WEST, LEVELS[-1]), *((u, rim(u) - .55) for u in us[::-1])])
    sheet(m, ROOF, wall.difference(holes), lambda u, h: south(u), (0, -1, 0), step)
    for a, b in zip(us, us[1:]):
        face(m, SILVER, [(a, south(a) - .1, rim(a) - .55), (b, south(b) - .1, rim(b) - .55), (b, south(b) - .1, rim(b)), (a, south(a) - .1, rim(a))], (0, -1, 0))
        face(m, SILVER, [(a, south(a) - .1, rim(a)), (b, south(b) - .1, rim(b)), (b, south(b) + .02, rim(b)), (a, south(a) + .02, rim(a))], (0, 0, 1))
        if sides > 20:
            face(m, SILVER, [(a, south(a) - .1, rim(a) - .55), (b, south(b) - .1, rim(b) - .55), (b, south(b), rim(b) - .55), (a, south(a), rim(a) - .55)], (0, 0, -1))
    side = [(edge(v), roof(edge(v), v)) for v in vs]
    shape = s.Polygon([(u, rim(u)) for u in us] + side[1:] + [(-u, h) for u, h in side[::-1]][:-1]).buffer(0)
    sheet(m, ROOF, shape.difference(holes), roof_v, (0, 1, 1), step * 2)
    if sides > 20:                      # the joints between the metal panels
        across = [s.box(-20, h - .05, 20, h + .05) for h in np.arange(114.5, 146, 2.1)]
        up = [s.box(u - .06, 100, u + .06, 150) for u in np.arange(-15, 16, 1.5)]
        room = holes.buffer(.1)
        sheet(m, DARK, s.union_all(across + up).intersection(shape).difference(room), lambda u, h: roof_v(u, h) + .06, (0, 1, 1), step * 2)
        sheet(m, DARK, s.union_all(up).intersection(wall).difference(room), lambda u, h: south(u) - .04, (0, -1, 0), step)
    for ring, (cu, ch) in zip(rings(sides), OPENINGS):
        c = np.array(ring.exterior.coords)
        for (u, h), (w, k) in zip(c, c[1:]):
            face(m, SILVER, [(u, south(u), h), (w, south(w), k), (w, roof_v(w, k), k), (u, roof_v(u, h), h)], (cu - (u + w) / 2, 0, ch - (h + k) / 2))


def turbine(m, cu, ch, turn, full=True):
    """A mast from the floor of the duct, a hub and five blades. 9 m across, so they almost touch the duct."""
    n = 8 if full else 4
    t = np.arange(n + 1) * 2 * np.pi / n
    if full:
        rows = [(.02, 4.3), (.38, 4.5), (.55, 5), (.55, 5.9), (.42, 6.6), (.05, 6.9)]
    else:
        rows = [(.05, 4.4), (.55, 5), (.45, 6.8)]
    for (r, v), (p, w) in zip(rows, rows[1:]):
        for a, b in zip(t, t[1:]):
            face(m, DARK, [(cu + r * np.cos(a), v, ch + r * np.sin(a)), (cu + r * np.cos(b), v, ch + r * np.sin(b)),
                           (cu + p * np.cos(b), w, ch + p * np.sin(b)), (cu + p * np.cos(a), w, ch + p * np.sin(a))], (np.cos((a + b) / 2), 0, np.sin((a + b) / 2)))
    for a, b in zip(t, t[1:]):
        x, y = (np.array([np.cos(k), np.sin(k)]) * .27 for k in (a, b))
        face(m, DARK, [(cu + x[0], 6 + x[1], ch - RADIUS), (cu + y[0], 6 + y[1], ch - RADIUS), (cu + y[0], 6 + y[1], ch), (cu + x[0], 6 + x[1], ch)], (x[0] + y[0], x[1] + y[1], 0))
    for k in range(5):
        a = turn + k * 2 * np.pi / 5
        along, across = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        p = [along * r + across * w for r, w in ((.4, -.2), (1.2, -.33), (4.25, -.08), (4.25, .08), (1.2, .2), (.4, .2))]
        for v, out in ((4.88, -1), (5.02, 1)):
            face(m, SILVER, [(cu + x, v, ch + y) for x, y in p], (0, out, 0))


def slot(m):
    """The long hatch in the roof under the openings, from the photo from the Monument."""
    for name, a, h0, h1, up in ((SILVER, 7.95, 128.9, 131.1, .12), (BLACK, 7.7, 129.1, 130.7, .2)):
        for u0, u1 in ((-a, 0), (0, a)):
            face(m, name, [(u, roof_v(u, h) + up, h + up) for u, h in ((u0, h0), (u1, h0), (u1, h1), (u0, h1))], (0, 1, 1))


def curved(m, name, u0, u1, h0, h1, out=0, n=None):
    """A piece of the south wall."""
    us = np.linspace(u0, u1, (n or max(1, round((u1 - u0) / 3.2))) + 1)
    for a, b in zip(us, us[1:]):
        face(m, name, [(a, south(a) - out, h0), (b, south(b) - out, h0), (b, south(b) - out, h1), (a, south(a) - out, h1)], (0, -1, 0))


def south_wall(m):
    rng = np.random.default_rng(8)
    unit = 2 * WEST / 40
    floors = LEVELS[::-1]
    for k, (high, low) in enumerate(zip(floors, floors[1:])):
        dashes = DASHES[k] if k < len(DASHES) else DASHES[15 + k % 12]
        white = {round(q * 39) for q in dashes}
        kinds, last = [], None
        for i in range(40):
            if i % 4 == 0:
                last = rng.choice([BLACK, GLASS, DARK], p=[.5, .1, .4])
            kinds.append(WHITE if i in white else last)
        i = 0
        while i < 40:
            j = i
            while j < 40 and kinds[j] == kinds[i]:
                j += 1
            curved(m, kinds[i], -WEST + i * unit, -WEST + j * unit, low + .4, high)
            i = j
        curved(m, ROOF, -WEST, WEST, low - .05, low + .4, .22, 8)
        us = np.linspace(-WEST, WEST, 9)
        for a, b in zip(us, us[1:]):
            for h, z in ((low - .05, -1), (low + .4, 1)):
                face(m, ROOF, [(a, south(a) + .1, h), (b, south(b) + .1, h), (b, south(b) - .22, h), (a, south(a) - .22, h)], (0, 0, z))
    for a, b in GROUPS:
        frame(m, floors[a], floors[b], 8)
    curved(m, ROOF, -WEST, WEST, FOOT, floors[-1], n=8)


def frame(m, high, low, n):
    """The white frame round a group of floors. Its top is grey."""
    curved(m, WHITE, -WEST, WEST, low, low + .45, .34, n)
    curved(m, SILVER, -WEST, WEST, high - .4, high, .34, n)
    us = np.linspace(-WEST, WEST, n + 1)
    for a, b in zip(us, us[1:]):
        face(m, SILVER, [(a, south(a) + .1, high), (b, south(b) + .1, high), (b, south(b) - .34, high), (a, south(a) - .34, high)], (0, 0, 1))
    for side in (1, -1):
        a, b = sorted((WEST * side, (WEST - .4) * side))
        curved(m, WHITE, a, b, low, high, .34, 1)
        face(m, WHITE, [(WEST * side, south(WEST) - .34, low), (WEST * side, south(WEST), low), (WEST * side, south(WEST), high), (WEST * side, south(WEST) - .34, high)], (side, 0, 0))


def podium(m, full=True):
    """The low part at the foot of the south wall. OSM gives its plan and three floors. No photo shows it."""
    us = np.linspace(-WEST, WEST, 13 if full else 7)
    out = lambda u: -1.65 + 1.75 * (abs(u) / WEST) ** 2.2
    ring = [(u, out(u)) for u in us]
    for (a, x), (b, y) in zip(ring, ring[1:]):
        face(m, DARK, [(a, x, FOOT), (b, y, FOOT), (b, y, 9.6), (a, x, 9.6)], (0, -1, 0))
        face(m, ROOF, [(a, x, 9.6), (b, y, 9.6), (b, south(b), 9.6), (a, south(a), 9.6)], (0, 0, 1))
        if full:
            for h in (3.1, 6.2, 9.25):  # a line at each floor
                face(m, SILVER, [(a, x - .06, h), (b, y - .06, h), (b, y - .06, h + .35), (a, x - .06, h + .35)], (0, -1, 0))


def foot(m, step=1.2):
    """The shops under the white skin stand back by 1.3 m. The entrance is under the notch."""
    for side in (1, -1):
        panel(m, BLACK, side, .9, 99, FOOT, LIP, -1.3, step=step * 2)
        slope(m, ROOF, side, .85, 99, lambda q: LIP, (0, 0), (-1.35, 0), (0, -1), step * 2)
        slope(m, ROOF, side, .85, 99, lambda q: LIP - .35, (0, 0), (0, .36), (1, 0), step * 2)
        if step < 2:
            panel(m, DARK, side, .9, 99, FOOT, .5, -1.22, step=2.4)
            panel(m, DARK, side, .9, 99, 3.6, 3.8, -1.24, step=2.4)
            for q in np.arange(2.4, 36, 2.4):
                panel(m, DARK, side, q - .09, q + .09, .4, LIP, -1.22)
            for q in np.arange(4.8, 34, 7.2):       # round columns under the edge of the skin
                c = flank(q, -.6, side)
                t = np.arange(9) * np.pi / 4
                for a, b in zip(t, t[1:]):
                    p, r = ((c[0] + .3 * np.cos(k), c[1] + .3 * np.sin(k)) for k in (a, b))
                    face(m, SILVER, [(*p, FOOT), (*r, FOOT), (*r, LIP), (*p, LIP)], (np.cos((a + b) / 2), np.sin((a + b) / 2), 0))
    # The glass porch with the doors.
    box(m, BLACK, -1.9, 1.9, 29.8, 31.4, FOOT, 4.6, (0, 1))
    box(m, ROOF, -2.2, 2.2, 29.8, 31.9, 4.6, LIP, ())
    if step < 2:
        for u in (-1.9, -.95, 0, .95, 1.9):
            box(m, DARK, u - .07, u + .07, 31.35, 31.5, FOOT, 4.6, (0, 1))
        box(m, DARK, -1.9, 1.9, 31.35, 31.48, 2.7, 2.9)


def full():
    m = Model(MATERIALS)
    flanks(m)
    notch(m)
    top(m)
    slot(m)
    for (u, h), turn in zip(OPENINGS, (.3, .5, .1)):
        turbine(m, u, h, turn)
    south_wall(m)
    podium(m)
    foot(m)
    return m


def simple():
    """The same shape for afar and for cars and people. The bands run straight and the south wall has fewer panels."""
    m = Model(MATERIALS)
    for side in (1, -1):
        q = .85
        for a, b in BANDS:
            panel(m, DARK, side, q, a, LIP, 143, top=lower, step=5)
            panel(m, WHITE, side, a, b, LIP, 143, top=lower, step=2.6)
            q = b
        for a, b in WINDOWS:
            panel(m, GLASS, side, a + .1, b - .1, LIP + 1, 143, .05, border, step=5)
        q = SPLIT
        for a, b in WINDOWS[3:]:
            panel(m, DARK, side, q, a, 88, 130, -.5, upper, lower, 3)
            panel(m, GLASS, side, a, b, 88, 130, -.5, upper, lower, 3)
            q = b
        panel(m, DARK, side, q, 99, 88, 130, -.5, upper, lower, 3)
        slope(m, WHITE, side, SPLIT, 99, lower, (0, 0), (-.6, 0), (0, 1), 5)
        slope(m, ROOF, side, .8, 99, upper, (0, 0), (-1.9, 0), (0, 1), 5)
        top_strip(m, side, np.linspace(.6, 31.2, 9), False)
        corner(m, side)
    notch_far(m)
    top(m, 14, 4, np.linspace(.6, 31.2, 9))
    for (u, h), turn in zip(OPENINGS, (.3, .5, .1)):
        turbine(m, u, h, turn, False)
    floors = LEVELS[::-1]
    curved(m, BLACK, -WEST, WEST, FOOT, floors[0], n=8)
    unit = 2 * WEST / 40
    for a, b in GROUPS:
        curved(m, WHITE, -WEST, WEST, floors[b], floors[b] + .6, .2, 6)
        for side in (1, -1):
            curved(m, WHITE, *sorted((WEST * side, (WEST - .5) * side)), floors[b], floors[a], .2, 1)
        for k in range(a, b, 2):
            for q in (DASHES[k] if k < 27 else DASHES[15 + k % 12]):
                i = round(q * 39)
                curved(m, WHITE, -WEST + i * unit, -WEST + (i + 1) * unit, floors[k + 1] - 1.5, floors[k] - .4, .15, 1)
    podium(m, False)
    foot(m, 3)
    return m


def notch_far(m):
    half, back = NOTCH
    end = edge(31.2)
    tip = roof(end, 31.2)
    for side in (1, -1):
        face(m, DARK, [(half * side, back, FOOT), (half * side, 32.2, FOOT), (half * side, 32.2, 106.8), (half * side, back, 107)], (-side, 0, 0))
        face(m, ROOF, [(end * side, 31.2, 106.3), (half * side, back, 106.3), (half * side, back, tip + 1), (end * side, 31.2, tip)], (0, 1, 0))
    face(m, BLACK, [(-half, back, FOOT), (half, back, FOOT), (half, back, tip + 1), (-half, back, tip + 1)], (0, 1, 0))


here = Path(__file__)
full().save(here.with_suffix(".glb"))
simple().save(here.with_name(here.stem + "-far.glb"))
