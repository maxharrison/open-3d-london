"""The Meridian Building with the Transit House, the Telescope Gallery and the Great Equatorial Building with its dome.
OSM way/268533454 v8 with its parts, way/268533446 v11, way/268533457 v8, way/268533459 v6 and way/268533517 v9.
u runs east along the north fronts, v runs north. Heights and the place of the tower come from cameras solved from
photos 28, 30, 33, 47 and 50, on the outline of OSM. y = 0 is the yard in front of the meridian line.
The upper floors of the tower, its dome and the roofs of the low wings have the heights of the 1 m LiDAR survey."""
from pathlib import Path

import numpy as np
import shapely as s
from parts import Site, cut, flat, sash

POINT, ORIGIN, ANGLE = (538883, 177331), (538888, 177320), 1.3

# Everything that depends on the ground. Heights are above the yard.
DEEP = -5                      # bottom of all walls
BAND = 3.5                     # top of the white band on all buildings. It is 3.4 to 3.5 m above the ground in photos 28 and 50.
DOOR = -.1                     # sill of the doors to the yard, and the glass in the meridian slot. The yard falls by 0.2 m to the east.
PORCH = .08                    # floor of the entrance porch on the north side
TOWER_DOOR = .15               # sill of the two doors of the dome tower
SOUTH = 0                      # sill of the south door, towards the garden
SOUTH_SLOT = -.35              # foot of the shutters on the garden side, where the ground is lower

STOCK, ARCH = "brick:stock", "brick:arch"              # the viewer draws its brick on everything called brick
MATERIALS = {STOCK: (0x8E7F69, 0, .9), ARCH: (0xA57A6A, 0, .9), "stucco": (0xEFE8DA, 0, .8), "glass": (0x56626A, .5, .15),
             "lead": (0x92979C, .1, .6), "dome": (0xB7C0AF, .05, .5), "dark": (0x25272E, .1, .6), "tile": (0x5C443B, 0, .9)}
FAR = {**MATERIALS, "pane": (0x62696D, 0, .5)}

N0, S0 = 4.25, -4.05
B1, MIDDLE, B2, TRANSIT = (9.2, 15.6), (3.85, 9.2), (-1.4, 3.85), (-8.25, -1.4)
EAST_WING, CENTRE, WEST_WING = (-13.04, -8.25), (-19.15, -13.04), (-24.75, -19.15)
CORNICE, APEX, PARAPET, ATTIC = 6.43, 8.2, 7.45, 8.6
LOW, LOW_APEX = 4.47, 6.3                              # the Transit House
WING_RIDGE = 6.2, 6.5                                  # the low wings beside the Telescope Gallery, east and west
SLOT = -4.83                                           # the meridian of 1851
TOWER, SIDE, WALK = (17.2, -8.8), 4.3, 5.3             # middle of the tower, and its walls and balcony from there
WING = (15.9, 19.1, -2.25)
TOWER_TOP, FLOOR = 9.6, 7.85
DOME, DOME_Y = 5.3, 11.8                              # radius and height of the middle of the great dome
HOOD = 10                                              # the shutter stands ten degrees east of north, as in photos 28 and 47


def octagon(r):
    a = np.radians(np.arange(8) * 45 + 22.5)
    return [(TOWER[0] + r / np.cos(np.pi / 8) * np.cos(q), TOWER[1] + r / np.cos(np.pi / 8) * np.sin(q)) for q in a]


def window(w, c, half, y0, y1, cols=3, rows=4, arch=True):
    """A sash window under a flat arch of red bricks."""
    h = sash(w, c, half, y0, y1, cols, rows, reveal=STOCK)
    if arch:
        w.relief(ARCH, s.Polygon([(c - half, y1), (c + half, y1), (c + half + .13, y1 + .3), (c - half - .13, y1 + .3)]), .012, .012, "none")
    return h


def round_window(w, c, half, y0, y1):
    """The large window with a round head in the middle of a front."""
    shape = w.opening(c, half, y0, y1, True, 10)
    w.relief("glass", shape, -.14, -.14, "none")
    w.relief("stucco", shape.difference(shape.buffer(-.08, join_style="mitre")), -.14, -.08, "holes")
    m = y1 - half
    for x in np.linspace(c - half, c + half, 5)[1:-1]:
        top = m + (half ** 2 - (x - c) ** 2) ** .5
        flat(w, "stucco", x - .018, x + .018, y0 + .08, top - .06, -.105)
    for y in np.linspace(y0, m, 5)[1:]:
        flat(w, "stucco", c - half + .08, c + half - .08, y - .02, y + .02, -.1)
    w.reveal(STOCK, shape, -.14)
    w.box("stucco", c - half - .1, c + half + .1, y0 - .13, y0, -.02, .1, (4,))
    ring = s.Point(c, m).buffer(half + .3, quad_segs=6).difference(s.Point(c, m).buffer(half, quad_segs=6)).intersection(s.box(c - 3, m, c + 3, 99))
    w.relief(ARCH, ring, .012, .012, "none")
    return shape


def door(w, c, half, y0, y1, frame=.14):
    shape = s.box(c - half, y0, c + half, y1)
    flat(w, "dark", c - half, c + half, y0, y1, -.2)
    w.reveal("stucco", shape, -.2)
    w.surround("stucco", shape, frame, 0, .06, False)
    return shape


def gable(m, w, s0, s1, y, apex, d=.38):
    """A brick gable on a white cornice with blocks, as on all the fronts."""
    c, t = (s0 + s1) / 2, .3
    w.sweep("lead", [(d, y + t - .06), (d + .03, y + t - .06), (d + .03, y + t + .005), (0, y + t + .02)], s0 - d - .03, s1 + d + .03)
    w.relief(STOCK, s.Polygon([(s0, y), (s1, y), (c, apex - .15)]), 0, 0, "none")
    w.sweep("stucco", [(0, y), (.08, y + .02), (.08, y + .12), (d - .06, y + .15), (d, y + t), (0, y + t)], s0 - d, s1 + d)
    a, b, k = s0 - d, s1 + d, (apex - y - t) / ((s1 - s0) / 2 + d)
    outer = s.Polygon([(a, y + t), (b, y + t), (c, apex)])
    drop = lambda q: s.Polygon([(a, y + t - q), (b, y + t - q), (c, apex - q)])
    w.relief("stucco", outer.difference(drop(.2)), 0, d)
    w.relief("stucco", outer.intersection(drop(.2)).difference(drop(.42)), 0, .1)
    n = max(3, round((s1 - s0) / .62))
    for i in range(n):
        x = s0 + (i + .5) * (s1 - s0) / n
        w.box("stucco", x - .07, x + .07, y + .04, y + .14, .08, d - .1, (4,))
        h = apex - abs(x - c) * k - .2
        if h - .12 > y + t:
            w.box("stucco", x - .07, x + .07, h - .13, h + .03, .1, d - .1, (4,))


def pitched(m, name, u0, v0, u1, v1, eave, ridge, over=.38, ends=.38):
    """A roof with its ridge from south to north."""
    c = (u0 + u1) / 2
    a, b, y0, y1 = u0 - over, u1 + over, v0 - ends, v1 + ends
    m.face(name, (b, y0, eave), (b, y1, eave), (c, y1, ridge), (c, y0, ridge))
    m.face(name, (a, y1, eave), (a, y0, eave), (c, y0, ridge), (c, y1, ridge))
    m.roll("lead", [[m.p(c - .14, v, ridge - .02), m.p(c, v, ridge + .08), m.p(c + .14, v, ridge - .02)] for v in (y1, y0)])


def eaves(m, a, b, y, d=.38):
    """The same cornice along a side wall."""
    w = m.front(a, b)
    w.sweep("stucco", [(0, y), (.08, y + .02), (.08, y + .12), (d - .06, y + .15), (d, y + .3), (0, y + .32)], 0, w.length)
    n = max(1, round(w.length / .62))
    for i in range(n):
        x = (i + .5) * w.length / n
        w.box("stucco", x - .07, x + .07, y + .04, y + .14, .08, d - .1, (4,))


def shutters(m, w, c, y, apex, bottom):
    """The black shutters over the slot for the telescope, from the ground to the gable."""
    half, f = .5, .17
    top = apex - .55
    flat(w, "dark", c - half, c + half, bottom, y, .05)
    w.relief("dark", s.Polygon([(c - half, y + .3), (c + half, y + .3), (c + half, top - .1), (c, top + .15), (c - half, top - .1)]), 0, .05)
    for q in (c - half - f, c + half):
        w.box("stucco", q, q + f, bottom, y, 0, .08, (4,))
        w.box("stucco", q, q + f, y + .3, top - .15, 0, .08, (4,))
    for x in np.linspace(c - half, c + half, 6)[1:-1]:
        for y0, y1 in ((BAND + .05, y - .03), (y + .33, top - .15)):
            flat(w, "lead", x - .008, x + .008, y0, y1, .056)
    w.box("dark", c - half - .25, c + half + .05, bottom + 2.15, bottom + 2.27, .05, .12, (4,))
    w.box("stucco", c - half - f - .05, c + half + f + .05, BAND - .33, BAND + .02, 0, .12, (4,))


def tower(m):
    """The octagon with its balcony, the stair wing, the great dome, its shutter and the railing on top."""
    ring, walk = octagon(SIDE), octagon(WALK)
    walls = m.sides(ring)                              # the first side faces north-east
    c = walls[0].length / 2
    for i, w in enumerate(walls):
        holes = []
        if i not in (1, 2):
            holes.append(window(w, c, .62, BAND + 1.5, BAND + 3.35, 4, 4))
            holes.append(window(w, c, .6, FLOOR + .12 if i == 4 else FLOOR + .5, FLOOR + 1.35, 4, 2))
            holes.append(door(w, c, .5, TOWER_DOOR, 2.6) if i == 0 else window(w, c, .62, .9, 2.75, 4, 4))
        cut(w, STOCK, DEEP, TOWER_TOP, holes)
    m.band("stucco", ring, BAND - .3, BAND, .06)
    top = [(0, TOWER_TOP), (.08, TOWER_TOP + .02), (.08, TOWER_TOP + .12), (.3, TOWER_TOP + .16), (.36, TOWER_TOP + .4), (0, TOWER_TOP + .42)]
    m.sweep("stucco", ring, top)
    for w in walls:
        w.row("stucco", .1, w.length - .1, .55, .14, TOWER_TOP + .04, TOWER_TOP + .14, .08, .27)
    m.deck("lead", s.Polygon(ring), TOWER_TOP + .4)
    # The wing.
    u0, u1, v1 = WING
    box = [(u0, TOWER[1] + SIDE), (u1, TOWER[1] + SIDE), (u1, v1), (u0, v1)]
    S, E, N, W = m.sides(box)
    x = lambda u: u1 - u
    doorway = door(N, x(17.95), .55, TOWER_DOOR, 2.55, .3)
    N.box("stucco", x(17.95) - 1.05, x(17.95) + 1.05, 2.85, 3.02, 0, .3)
    holes = [window(N, x(17.65), .45, FLOOR + .6, FLOOR + 1.4, 3, 2), window(N, x(17.7), .45, BAND + 1.5, BAND + 3.3), doorway]
    cut(N, STOCK, DEEP, TOWER_TOP, holes); cut(E, STOCK, DEEP, TOWER_TOP); cut(W, STOCK, DEEP, TOWER_TOP)
    m.band("stucco", box[1:] + box[:1], BAND - .3, BAND, .06, False)
    m.band("stucco", box[1:] + box[:1], FLOOR - .3, FLOOR, .06, False)
    m.sweep("stucco", box[1:] + box[:1], top, False)
    for w in (E, N):
        w.row("stucco", .1, w.length - .1, .55, .14, TOWER_TOP + .04, TOWER_TOP + .14, .08, .27)
    m.deck("lead", s.box(u0, TOWER[1] + SIDE, u1, v1), TOWER_TOP + .4)
    # The dark slot between the wing and the entrance block.
    w = m.front((u0 + .05, v1 - .6), (B1[1] - .1, v1 - .6))
    flat(w, "dark", 0, w.length, 0, FLOOR, 0)
    # The balcony, up to the wing on one side and the south front on the other.
    block = s.union_all([s.box(u0, TOWER[1], u1, 9), s.box(0, S0, 40, 9)])
    plate = s.Polygon(walk).difference(s.Polygon(ring)).difference(block)
    m.deck("lead", plate, FLOOR); m.deck("stucco", plate, FLOOR - .16, True)
    for a, b in zip(walk, [*walk[1:], walk[0]]):
        line = s.LineString([a, b]).difference(block)
        for g in s.get_parts(line):
            if g.length < .3:
                continue
            q = list(g.coords); w = m.front(q[0], q[1]); L = w.length
            w.box("stucco", 0, L, FLOOR - .28, FLOOR + .02, -.12, .05)
            w.box("stucco", 0, L, FLOOR + .98, FLOOR + 1.1, -.12, .04)
            w.box("stucco", 0, L, FLOOR + .06, FLOOR + .14, -.08, 0)
            n = max(1, round(L / .22))
            for k in range(n + 1):
                x = np.clip(k * L / n, .08, L - .08)
                t = .1 if k in (0, n) or k % 7 == 0 else .045
                w.box("stucco", x - t, x + t, FLOOR + .1, FLOOR + 1.0, -.08, .01, (0, 1))
            if L > 3:
                for x in (.8, L - .8):
                    for p, r in (((x, FLOOR - .3, -.95), (x, FLOOR - 1.25, -.98)), ((x, FLOOR - .35, -.1), (x, FLOOR - 1.2, -.95))):
                        m.beam("dark", w.at(*p), w.at(*r), .1, .14, w.normal)
    # The dome is wider than the tower.
    rows = [(4.3, TOWER_TOP + .4), (4.75, DOME_Y - 1.4), (5.12, DOME_Y - .8)]
    rows += [(DOME * np.cos(q), DOME_Y + DOME * np.sin(q)) for q in np.linspace(0, np.radians(76), 9)] + [(0, DOME_Y + DOME)]
    m.lathe("dome", *TOWER, rows, 48)
    for k in range(48):
        a = k * 2 * np.pi / 48
        at = lambda r, h, e: m.p(TOWER[0] + r * np.cos(a) - e * np.sin(a), TOWER[1] + r * np.sin(a) + e * np.cos(a), h)
        m.roll("dome", [[at(r - .01, h, -.05), at(r + .07, h, 0), at(r - .01, h, .05)] for r, h in rows[:-1]])
    q = np.radians(HOOD)
    along, side = np.array([np.sin(q), np.cos(q)]), np.array([np.cos(q), -np.sin(q)])
    ph = np.radians(np.linspace(-19, 199, 27))
    at = lambda r, x, f: m.p(*(np.array(TOWER) + along * (r ** 2 - x ** 2) ** .5 * np.cos(f) + side * x), DOME_Y + (r ** 2 - x ** 2) ** .5 * np.sin(f))
    xs, r = (-1.55, -1.3, -.5, .5, 1.3, 1.55), DOME + .24
    level = lambda x: r if abs(x) > 1.2 else r - .1
    for a, b in zip(ph, ph[1:]):
        for x, z in zip(xs, xs[1:]):
            A, B, C, D = at(level(x), x, a), at(level(z), z, a), at(level(z), z, b), at(level(x), x, b)
            m.add("dome", [[A, C, B], [A, D, C]])
        for x, sign in ((xs[0], -1), (xs[-1], 1)):
            A, B, C, D = at(DOME - .3, x, a), at(r, x, a), at(r, x, b), at(DOME - .3, x, b)
            f = np.array([[A, C, B], [A, D, C]])
            m.add("dome", f if sign < 0 else f[:, ::-1])
    y = DOME_Y + DOME + .2
    m.lathe("dome", *TOWER, [(2.0, y - .55), (2.0, y - .02), (0, y)], 24)
    n = 40
    for k in range(n):
        a = k * 2 * np.pi / n
        p = lambda rr, h, e=0: m.p(TOWER[0] + rr * np.cos(a) - e * np.sin(a), TOWER[1] + rr * np.sin(a) + e * np.cos(a), h)
        out = np.array([np.cos(a), 0, -np.sin(a)])
        t = .1 if k % 5 == 0 else .05
        m.beam("dark", p(1.98, y - .3), p(1.72, y + .4), t, .08, out)
        m.beam("dark", p(1.72, y + .4), p(1.76, y + (1.25 if k % 5 == 0 else 1.05)), t, .08, out)
    for rr, h in ((1.79, y + .15), (1.74, y + .85)):
        for k in range(24):
            a, b = k * np.pi / 12, (k + 1) * np.pi / 12
            g = lambda q: m.p(TOWER[0] + rr * np.cos(q), TOWER[1] + rr * np.sin(q), h)
            m.beam("dark", g(a), g(b), .08, .08, [0, 1, 0])


def entrance(m, w):
    """Three arches with a porch behind them, in the north front."""
    holes, x = [], lambda u: B1[1] - u
    for u in (14.22, 12.48, 10.72):
        c = x(u)
        a = w.opening(c, .5, PORCH, 2.88, True, 10)
        holes.append(a)
        w.reveal(STOCK, a, -.45)
        m0 = 2.38
        ring = s.Point(c, m0).buffer(.82, quad_segs=6).difference(s.Point(c, m0).buffer(.5, quad_segs=6)).intersection(s.box(c - 2, m0, c + 2, 9))
        w.relief(ARCH, ring, .012, .012, "none")
    for a, b in ((0, x(14.22) - .5), (x(14.22) + .5, x(12.48) - .5), (x(12.48) + .5, x(10.72) - .5), (x(10.72) + .5, x(10.72) + 1.2)):
        w.box("stucco", a, b, 2.17, 2.36, -.45, .05, (4,))
    # The porch.
    u0, u1, v0, v1 = B1[0] + .3, B1[1] - .3, N0 - 2.6, N0 - .45
    back = m.front((u1, v0), (u0, v0))
    flat(back, STOCK, 0, back.length, PORCH, 3.2, 0)
    for u in (14.22, 12.48, 10.72):
        flat(back, "dark", u1 - u - .5, u1 - u + .5, PORCH, 2.3, .02)
    m.face(STOCK, (u0, v0, PORCH), (u0, v1, PORCH), (u0, v1, 3.2), (u0, v0, 3.2)); m.face(STOCK, (u1, v1, PORCH), (u1, v0, PORCH), (u1, v0, 3.2), (u1, v1, 3.2))
    m.deck(STOCK, s.box(u0, v0, u1, N0), PORCH); m.deck("stucco", s.box(u0, v0, u1, v1), 3.2, True)
    return holes


def main(m):
    """The entrance block, the part with the shop windows and the block under the small dome."""
    b, n, z = B1[1], m.front((B1[1], N0), (B2[0], N0)), m.front((TRANSIT[1], S0), (B1[1], S0))
    x = lambda u: b - u
    holes = entrance(m, n)
    for c, side in ((12.4, 1.68), (1.22, 1.62)):
        holes += [window(n, x(c + q), .29, BAND + .77, BAND + 2.06, 2, 4) for q in (side, -side)] + [round_window(n, x(c), .58, BAND + .77, BAND + 2.62)]
    for c in (7.83, 5.24):
        holes += [window(n, x(c), .45, BAND + .8, BAND + 2.47), window(n, x(c), .45, 1.05, 2.8)]
    holes += [window(n, x(2.85), .29, 1.05, 2.8, 2, 4), door(n, x(1.2), .5, DOOR, 2.6), window(n, x(-.55), .29, 1.05, 2.8, 2, 4)]
    cut(n, STOCK, DEEP, CORNICE, holes)
    y, holes = lambda u: u - TRANSIT[1], []
    for u in (0, 2.5, 5.1, 7.4):
        holes += [window(z, y(u), .4, BAND + .85, BAND + 2.2), window(z, y(u), .4, 1.1, 2.9)]
    for u in (10.45, 12.4, 14.35):
        holes += [window(z, y(u), .33, BAND + .8, BAND + 2.0, 2, 4)]
        holes.append(door(z, y(u), .5, SOUTH, 2.6) if u == 12.4 else window(z, y(u), .33, 1.1, 2.9, 2, 4))
    cut(z, STOCK, DEEP, CORNICE, holes)
    e, wside = m.front((b, S0), (b, N0)), m.front((B2[0], N0), (B2[0], S0))
    side = s.box(6.7, PORCH, 7.8, 2.3)
    e.reveal(STOCK, side, -.45); flat(e, "dark", 6.7, 7.8, PORCH, 2.3, -.45)
    e.box("stucco", 6.55, 7.95, 2.3, 2.75, 0, .05, (4,))
    cut(e, STOCK, DEEP, CORNICE, [side, window(e, 4.6, .4, .9, 2.75), window(e, 2.4, .4, .9, 2.75)])
    cut(wside, STOCK, LOW, CORNICE)
    ring = [(b, S0), (b, N0), (B2[0], N0)]
    m.band("stucco", [(B2[0], S0), *ring], BAND - .3, BAND, .06, False)
    # A plain white band and a parapet between the gables and along the east side.
    for a, c in (((MIDDLE[1], N0), (MIDDLE[0], N0)), ((MIDDLE[0], S0), (MIDDLE[1], S0)), ((b, S0), (b, N0))):
        w = m.front(a, c)
        w.box("stucco", 0, w.length, CORNICE, CORNICE + .3, 0, .1, (4,))
        cut(w, STOCK, CORNICE, PARAPET)
        w.box("lead", 0, w.length, PARAPET - .04, PARAPET + .04, -.3, .05)
        w.box(STOCK, 0, w.length, CORNICE + .3, PARAPET - .04, -.3, 0, (0, 1, 2, 3, 5))
    m.deck("lead", s.box(MIDDLE[0], S0, b, N0), CORNICE + .4)
    for a, c in (B1, B2):
        gable(m, n, x(c), x(a), CORNICE, APEX); gable(m, z, y(a), y(c), CORNICE, APEX)
    # The corners of the parapet behind the entrance gable, and its lead roof.
    pitched(m, "lead", B1[0], S0, B1[1], N0, CORNICE + .3, APEX, .02)
    m.block(STOCK, b - .9, N0 - .32, b, N0 - .02, CORNICE + .3, PARAPET); m.block(STOCK, B1[0], N0 - .32, B1[0] + .9, N0 - .02, CORNICE + .3, PARAPET)
    # The brick box and the small dome over the second block, with a lead roof to the south of them.
    v0 = -1.0
    m.extrude(STOCK, s.box(B2[0], v0, B2[1], N0 - .35), CORNICE, ATTIC, lid=False)
    m.parapet(STOCK, s.box(B2[0], v0, B2[1], N0 - .35), ATTIC - .3, ATTIC, .3, "lead", "lead")
    m.sweep("lead", [(B2[0], v0), (B2[1], v0), (B2[1], N0 - .35), (B2[0], N0 - .35)], [(0, ATTIC - .05), (.06, ATTIC - .05), (.06, ATTIC + .03), (-.3, ATTIC + .03)])
    c, (a, d) = 1.22, B2
    k = (APEX - CORNICE - .3) / ((d - a) / 2 + .38)
    for w0, w1 in ((v0, S0 - .38), (N0 - .35, N0 + .38)):
        lo, hi = min(w0, w1), max(w0, w1)
        m.face("lead", (d + .38, lo, CORNICE + .3), (d + .38, hi, CORNICE + .3), (c, hi, APEX), (c, lo, APEX))
        m.face("lead", (a - .38, hi, CORNICE + .3), (a - .38, lo, CORNICE + .3), (c, lo, APEX), (c, hi, APEX))
    eaves(m, (a, v0), (a, S0), CORNICE); eaves(m, (d, S0), (d, v0), CORNICE)
    r, u, v = 1.6, 1.2, 1.3
    arc = [(r * np.cos(q), ATTIC + .4 + r * np.sin(q)) for q in np.linspace(0, 1.45, 7)]
    m.lathe("lead", u, v, [(r, ATTIC - .3), *arc, (0, ATTIC + .41 + r)], 24)
    for q in range(12):
        t = q * np.pi / 6
        at = lambda rr, h, e: m.p(u + rr * np.cos(t) - e * np.sin(t), v + rr * np.sin(t) + e * np.cos(t), h)
        m.roll("lead", [[at(rr - .01, h, -.035), at(rr + .045, h, 0), at(rr - .01, h, .035)] for rr, h in arc])
    chimney(m, -1.0, -3.4, -.2, -2.6, CORNICE + .3, 8.3)
    # The flagpole with its two stays.
    m.lathe("stucco", 14.95, 3.6, [(.1, CORNICE + .4), (.08, 12), (.06, 18.5), (.1, 18.6), (0, 18.75)], 8)
    for u in (11.6, 13.6):
        m.beam("dark", m.p(14.95, 3.6, 10.2), m.p(u, N0, APEX - abs(u - 12.4) * .4 - .05), .1, .1, [0, 0, 1])
    for w, c in ((z, y(3.95)), (z, y(9.05))):
        w.box("dark", c - .05, c + .05, DEEP, CORNICE, 0, .11, (4,))


def chimney(m, u0, v0, u1, v1, y0, y1):
    m.block(STOCK, u0, v0, u1, v1, y0, y1)
    m.block(STOCK, u0 - .07, v0 - .07, u1 + .07, v1 + .07, y1 - .22, y1, "lead", True)


def transit(m):
    """The Transit House, with the slot over the meridian in both gables."""
    (a, b), v1 = TRANSIT, 7.35
    n, z = m.front((b, v1), (a, v1)), m.front((a, S0), (b, S0))
    x, y = lambda u: b - u, lambda u: u - a
    cut(n, STOCK, DEEP, LOW, [window(n, x(u), .47, .9, 2.72) for u in (-2.8, -6.68)])
    cut(z, STOCK, DEEP, LOW, [window(z, y(u), .47, .95, 2.68) for u in (-3.3, -6.4)])
    for u0, u1, w in ((b, b, m.front((b, N0), (b, v1))), (a, a, m.front((a, v1), (a, S0)))):
        cut(w, STOCK, DEEP, LOW)
        w.box("stucco", 0, w.length, BAND - .3, BAND, 0, .06, (4,))
    gable(m, n, 0, n.length, LOW, LOW_APEX); gable(m, z, 0, z.length, LOW, LOW_APEX)
    for w in (n, z):
        w.box("stucco", 0, w.length, BAND - .3, BAND, 0, .06, (4,))
    shutters(m, n, x(SLOT), LOW, LOW_APEX, DOOR); shutters(m, z, y(SLOT), LOW, LOW_APEX, SOUTH_SLOT)
    c = x(SLOT)
    n.box("glass", c - .42, c + .42, DOOR, DOOR + 2.1, .05, .08, (4,))
    n.box("stucco", c - .02, c + .02, DOOR, DOOR + 2.1, .08, .1, (4,))
    eaves(m, (b, N0), (b, v1), LOW); eaves(m, (a, v1), (a, S0), LOW)
    c = (a + b) / 2
    for q0, q1, name in ((S0 - .38, S0 + .7, "lead"), (S0 + .7, v1 - .7, "tile"), (v1 - .7, v1 + .38, "lead")):
        m.face(name, (b + .38, q0, LOW + .3), (b + .38, q1, LOW + .3), (c, q1, LOW_APEX), (c, q0, LOW_APEX))
        m.face(name, (a - .38, q1, LOW + .3), (a - .38, q0, LOW + .3), (c, q0, LOW_APEX), (c, q1, LOW_APEX))
    m.roll("lead", [[m.p(c - .16, v, LOW_APEX - .06), m.p(c, v, LOW_APEX + .07), m.p(c + .16, v, LOW_APEX - .06)] for v in (v1 + .38, S0 - .38)])
    for q in (-1, 1):                                  # the strips of glass beside the ridge
        r = [(c + q * (.45 + .9 * t), v, LOW_APEX + .05 - (.45 + .9 * t) * (LOW_APEX - LOW - .3) / 3.8) for t, v in ((1, S0 + 1), (1, v1 - 1), (0, v1 - 1), (0, S0 + 1))]
        m.face("lead", *(r if q > 0 else r[::-1]))
    n.box("dark", n.length - .14, n.length - .04, DEEP, LOW, 0, .11, (4,))


def gallery(m):
    """The Telescope Gallery: a tall block with a gable between two low wings with a slot in the parapet."""
    a, b = CENTRE
    v0, v1 = -.95, 7.33
    ring = [(a, v0), (b, v0), (b, v1), (a, v1)]
    S, E, N, W = m.sides(ring)
    c = N.length / 2
    holes = [window(N, c + q * 1.65, .3, BAND + .77, BAND + 2.06, 2, 4) for q in (-1, 1)] + [round_window(N, c, .58, BAND + .77, BAND + 2.62)]
    holes += [door(N, c - 1.0, .5, DOOR, 2.65), window(N, c + 1.6, .45, 1.05, 2.8), window(N, c + .35, .29, 1.05, 2.8, 2, 4)]
    cut(N, STOCK, DEEP, CORNICE, holes)
    holes = [window(S, c + q * 1.65, .4, y0, y1) for q in (-1, 1) for y0, y1 in ((BAND + .8, BAND + 2.3), (1.05, 2.8))]
    cut(S, STOCK, DEEP, CORNICE, holes); cut(E, STOCK, DEEP, CORNICE); cut(W, STOCK, DEEP, CORNICE)
    m.band("stucco", ring, BAND - .3, BAND, .06)
    for w in (N, S):
        gable(m, w, 0, w.length, CORNICE, APEX)
    eaves(m, ring[1], ring[2], CORNICE); eaves(m, ring[3], ring[0], CORNICE)
    u = (a + b) / 2
    for q0, q1, name in ((v0 - .38, v0 + .9, "lead"), (v0 + .9, v1 - .9, "tile"), (v1 - .9, v1 + .38, "lead")):
        m.face(name, (b + .38, q0, CORNICE + .3), (b + .38, q1, CORNICE + .3), (u, q1, APEX), (u, q0, APEX))
        m.face(name, (a - .38, q1, CORNICE + .3), (a - .38, q0, CORNICE + .3), (u, q0, APEX), (u, q1, APEX))
    m.roll("lead", [[m.p(u - .2, v, APEX - .08), m.p(u, v, APEX + .07), m.p(u + .2, v, APEX - .08)] for v in (v1 + .38, v0 - .38)])
    chimney(m, b - .95, .3, b - .1, 1.3, CORNICE + .3, 8.9)
    top = 4.45
    for (u0, u1), low, high, ridge in ((EAST_WING, -.42, 6.75, WING_RIDGE[0]), (WEST_WING, -.5, 6.85, WING_RIDGE[1])):
        r = [(u0, low), (u1, low), (u1, high), (u0, high)]
        S, E, N, W = m.sides(r)
        c = N.length / 2
        slot = s.box(c - .3, DOOR + .25, c + .3, top)
        holes = [window(N, c + q * 1.45, .43, 1.0, 2.75) for q in (-1, 1)]
        cut(N, STOCK, DEEP, top, [*holes, slot])
        flat(N, "dark", c - .3, c + .3, DOOR + .25, 3.75, -.12)
        N.reveal(STOCK, slot, -.3)
        cut(S, STOCK, DEEP, top, [window(S, c + q * 1.45, .43, 1.0, 2.75) for q in (-1, 1)])
        cut(E if u0 == CENTRE[1] else W, STOCK, DEEP, top)
        for w0, w1 in ((0, c - .3), (c + .3, N.length)):
            N.box("stucco", w0, w1, BAND - .3, BAND, 0, .06, (4,)); N.box("lead", w0, w1, top - .06, top + .02, -.3, .05)
        S.box("stucco", 0, S.length, BAND - .3, BAND, 0, .06, (4,)); S.box("lead", 0, S.length, top - .06, top + .02, -.3, .05)
        if u0 == WEST_WING[0]:
            W.box("stucco", 0, W.length, BAND - .3, BAND, 0, .06, (4,)); W.box("lead", 0, W.length, top - .06, top + .02, -.3, .05)
        mid, eave = (low + high) / 2, 3.8
        for w in (m.front((u0, high - .3), (u1, high - .3)), m.front((u1, low + .3), (u0, low + .3))):
            flat(w, STOCK, 0, w.length, eave, top - .05, 0)
        if u0 == WEST_WING[0]:
            flat(m.front((u0 + .3, low), (u0 + .3, high)), STOCK, 0, high - low, eave, top - .05, 0)
        end = 1.6 if u0 == WEST_WING[0] else 0
        m.face("tile", (u0 + .3 * bool(end), low + .3, eave), (u1, low + .3, eave), (u1, mid, ridge), (u0 + end, mid, ridge))
        m.face("tile", (u1, high - .3, eave), (u0 + .3 * bool(end), high - .3, eave), (u0 + end, mid, ridge), (u1, mid, ridge))
        if end:
            m.face("tile", (u0 + .3, high - .3, eave), (u0 + .3, low + .3, eave), (u0 + end, mid, ridge))


def build():
    m = Site(MATERIALS, POINT, ORIGIN, ANGLE)
    main(m); transit(m); gallery(m); tower(m)
    return m


def far():
    m = Site(FAR, POINT, ORIGIN, ANGLE)
    n, z = m.front((B1[1], N0), (B2[0], N0)), m.front((B2[0], S0), (B1[1], S0))

    def house(u0, v0, u1, v1, y, eave, apex, name="lead"):
        """A block with gables to the north and south."""
        c, d = (u0 + u1) / 2, .36
        m.block(STOCK, u0, v0, u1, v1, DEEP, y)
        a, b, p, q = u0 - d, u1 + d, v0 - d, v1 + d
        for f in (((a, p, eave), (b, p, eave), (c, p, apex)), ((b, q, eave), (a, q, eave), (c, q, apex))):
            m.face("stucco", *f)
        m.extrude("stucco", s.box(a, p, b, q), y, eave, bottom=True, lid=False)
        m.face(name, (b, p, eave), (b, q, eave), (c, q, apex), (c, p, apex)); m.face(name, (a, q, eave), (a, p, eave), (c, p, apex), (c, q, apex))
        for w in (m.front((b, q), (a, q)), m.front((a, p), (b, p))):
            L, k = w.length, (apex - eave) / (w.length / 2)
            w.relief(STOCK, s.Polygon([(1.0, eave + .05), (L - 1.0, eave + .05), (L / 2, apex - .42)]), .03, .03, "none")
        for w in (m.front((u1, v1), (u0, v1)), m.front((u0, v0), (u1, v0))):
            flat(w, "stucco", 0, w.length, BAND - .3, BAND, .05)

    house(B1[0], S0, B1[1], N0, CORNICE, CORNICE + .3, APEX); house(B2[0], S0, B2[1], N0, CORNICE, CORNICE + .3, APEX)
    house(TRANSIT[0], S0, TRANSIT[1], 7.35, LOW, LOW + .3, LOW_APEX, "tile"); house(CENTRE[0], -.95, CENTRE[1], 7.33, CORNICE, CORNICE + .3, APEX, "tile")
    m.block(STOCK, MIDDLE[0], S0, MIDDLE[1], N0, DEEP, PARAPET, "lead"); m.block(STOCK, B1[1] - .9, S0, B1[1], N0 - .02, CORNICE, PARAPET, "lead")
    for w, a, b in ((n, B1[1] - MIDDLE[1], B1[1] - MIDDLE[0]), (z, MIDDLE[0] - B2[0], MIDDLE[1] - B2[0])):
        flat(w, "stucco", a, b, CORNICE, CORNICE + .3, .05); flat(w, "stucco", a, b, BAND - .3, BAND, .05)
    e = m.front((B1[1], S0), (B1[1], N0))
    flat(e, "stucco", 0, e.length, CORNICE, CORNICE + .3, .05); flat(e, "stucco", 0, e.length, BAND - .3, BAND, .05)
    m.block(STOCK, B2[0], -1, B2[1], N0 - .35, CORNICE, ATTIC, "lead")
    m.lathe("lead", 1.2, 1.3, [(1.5, ATTIC), (1.5, ATTIC + .25), (1.3, ATTIC + 1.0), (.8, ATTIC + 1.5), (0, ATTIC + 1.76)], 10)
    for (u0, u1), low, high, ridge in ((EAST_WING, -.42, 6.75, WING_RIDGE[0]), (WEST_WING, -.5, 6.85, WING_RIDGE[1])):
        m.block(STOCK, u0, low, u1, high, DEEP, 4.45, "tile")
        v = (low + high) / 2
        m.face("tile", (u0, low, 4.45), (u1, low, 4.45), (u1, v, ridge), (u0, v, ridge)); m.face("tile", (u1, high, 4.45), (u0, high, 4.45), (u0, v, ridge), (u1, v, ridge))
        m.face("tile", (u0, high, 4.45), (u0, low, 4.45), (u0, v, ridge)); m.face("tile", (u1, low, 4.45), (u1, high, 4.45), (u1, v, ridge))
        for w in (m.front((u1, high), (u0, high)), m.front((u0, low), (u1, low))):
            flat(w, "stucco", 0, w.length, BAND - .3, BAND, .04)
            for q in (-1.45, 1.45):
                flat(w, "pane", w.length / 2 + q - .43, w.length / 2 + q + .43, 1.0, 2.75, .04)
    m.block(STOCK, -1, -3.4, -.2, -2.6, CORNICE + .3, 8.3, "lead"); m.block(STOCK, CENTRE[1] - .95, .3, CENTRE[1] - .1, 1.3, CORNICE + .3, 8.9, "lead")
    x = lambda u: B1[1] - u
    for u in (14.22, 12.48, 10.72):
        flat(n, ARCH, x(u) - .8, x(u) + .8, 2.4, 3.15, .03); flat(n, "dark", x(u) - .5, x(u) + .5, 0, 2.75, .05)
    for c in (12.4, 1.22):
        for q, h, t in ((-1.65, .29, 2.06), (0, .58, 2.6), (1.65, .29, 2.06)):
            flat(n, ARCH, x(c + q) - h - .1, x(c + q) + h + .1, BAND + t, BAND + t + .25, .03); flat(n, "pane", x(c + q) - h, x(c + q) + h, BAND + .77, BAND + t, .04)
    for u in (7.83, 5.24):
        for y0 in (1.05, BAND + .8):
            flat(n, "pane", x(u) - .45, x(u) + .45, y0, y0 + 1.7, .04)
    for u in (0, 2.5, 5.1, 7.4, 10.45, 14.35):
        for y0 in (1.1, BAND + .85):
            flat(z, "pane", u - B2[0] - .4, u - B2[0] + .4, y0, y0 + 1.6, .04)
    w = m.front((CENTRE[1], 7.33), (CENTRE[0], 7.33))
    for q, h in ((-1.65, .3), (0, .58), (1.65, .3)):
        flat(w, "pane", w.length / 2 + q - h, w.length / 2 + q + h, BAND + .77, BAND + 2.3, .04)
    for w, c in ((m.front((TRANSIT[1], 7.35), (TRANSIT[0], 7.35)), TRANSIT[1] - SLOT), (m.front((TRANSIT[0], S0), (TRANSIT[1], S0)), SLOT - TRANSIT[0])):
        flat(w, "stucco", c - .67, c + .67, SOUTH_SLOT, LOW, .06); flat(w, "dark", c - .5, c + .5, SOUTH_SLOT, LOW, .09)
        w.relief("dark", s.Polygon([(c - .5, LOW + .3), (c + .5, LOW + .3), (c + .5, LOW_APEX - .65), (c, LOW_APEX - .45), (c - .5, LOW_APEX - .65)]), .42, .42, "none")
        for q in (-1.95, 1.95):
            flat(w, "pane", c + q - .47, c + q + .47, .9, 2.7, .04)
    m.extrude(STOCK, s.Polygon(octagon(SIDE)), DEEP, TOWER_TOP, "lead")
    m.extrude("stucco", s.Polygon(octagon(SIDE + .33)), TOWER_TOP, TOWER_TOP + .4, "lead", True)
    for i, w in enumerate(m.sides(octagon(SIDE))):
        if i not in (1, 2):
            flat(w, "stucco", 0, w.length, BAND - .3, BAND, .04); c = w.length / 2
            flat(w, "pane", c - .62, c + .62, BAND + 1.5, BAND + 3.35, .04); flat(w, "pane", c - .62, c + .62, .9, 2.75, .04)
    u0, u1, v1 = WING
    m.block(STOCK, u0, TOWER[1] + 3, u1, v1, DEEP, TOWER_TOP); m.block("stucco", u0 - .1, TOWER[1] + 3, u1 + .33, v1 + .33, TOWER_TOP, TOWER_TOP + .4, "lead", True)
    w = m.front((u1, v1), (u0, v1))
    for y in (BAND, FLOOR):
        flat(w, "stucco", 0, w.length, y - .3, y, .04)
    plate = s.Polygon(octagon(WALK)).difference(s.union_all([s.box(u0, TOWER[1], u1, 9), s.box(0, S0, 40, 9)]))
    m.extrude("stucco", plate.difference(s.Polygon(octagon(SIDE - .1))), FLOOR - .3, FLOOR, "lead", True)
    rim = plate.difference(s.Polygon(octagon(WALK - .5)))
    m.extrude("stucco", rim, FLOOR, FLOOR + 1.1)
    m.lathe("dome", *TOWER, [(4.3, TOWER_TOP + .4), *[(r, DOME_Y + h) for r, h in ((5.1, -1), (5.35, 0), (5.22, 1.3), (4.6, 2.7), (3.45, 4.05), (2.0, 4.95), (2.0, 5.5), (0, 5.55))]], 20)
    m.lathe("dark", *TOWER, [(r, DOME_Y + h) for r, h in ((1.5, 5.5), (1.75, 5.55), (1.75, 6.5), (1.25, 6.5), (1.25, 5.5))], 12)
    return m


if __name__ == "__main__":
    here = Path(__file__).with_suffix("")
    build().save(f"{here}.glb")
    far().save(f"{here}-far.glb")
