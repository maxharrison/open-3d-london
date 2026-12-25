"""The Altazimuth Pavilion: a round room under a dome with an arm to the north and one to the south.
OSM way/268533441 v6 with its parts way/1462323346 to way/1462323351 v1. u runs east, v north, from the middle of the dome.
Heights in this file are proportions of photos 34 to 38, for a dome of 7.8 m as in OSM. The 1 m LiDAR survey has the dome
8.9 m and the arms 5.6 m above the paving, so everything is made taller by one factor at the end."""
from pathlib import Path

import numpy as np
import shapely as s
from parts import Site, cut, flat

POINT, ORIGIN, ANGLE = (538926, 177278), (538926.45, 177269.85), 1.6

TALLER = 1.138                 # the survey over the proportions below
# Everything that depends on the ground. The paving falls from 0.17 m above y = 0 at the south door to 0.17 m below it at the north door.
DEEP = -5                      # bottom of all walls
LEDGE = .32                    # top of the brick plinth, above the paving
SOUTH_SILL = .2                # sill of the south door, level with the paving but for a slab
NORTH_SILL = .5                # sill of the north door, three steps above the paving

BRICK, CLAY = "brick:red", "terracotta"
MATERIALS = {BRICK: (0xA8705A, 0, .9), CLAY: (0xB08E76, 0, .8), "lead": (0x969BA1, .1, .6), "sash": (0xF1F0EC, 0, .6), "glass": (0x6B767C, .5, .15),
             "dark": (0x26282B, .1, .6), "door": (0x66717B, 0, .6), "gold": (0xD9AE48, .5, .4)}
FAR = {**MATERIALS, "pane": (0x666D71, 0, .5)}

HALF, SOUTH, NORTH = 1.78, -5.5, 5.95
STRING, EAVES, SHOULDER, TOP = 3.37, 4.15, 4.88, 5.76
RADIUS, SPRING, DOME = 3.75, 4.92, 3.0
a0 = np.degrees(np.arcsin(HALF / RADIUS))
TURNS = np.linspace(a0, 180 - a0, 5)
LOBE = [(RADIUS * np.sin(np.radians(q)), RADIUS * np.cos(np.radians(q))) for q in TURNS]      # the east side, from north to south
PLAN = [(HALF, SOUTH), *LOBE[::-1], (HALF, NORTH), (-HALF, NORTH), *[(-u, v) for u, v in LOBE], (-HALF, SOUTH)]
ROOF = [(.03, EAVES), (0, EAVES + .3), (-.14, EAVES + .52), (-.4, EAVES + .7), (-.78, EAVES + .78)]   # out from the wall, and height


def window(w, c):
    """A white window with a curved head, small panes above and one large pane below."""
    h, y0, y1 = .46, .82, 2.62
    t = np.linspace(0, 1, 7)
    head = lambda q, x=h: [(c + x * (1 - 2 * k), y1 - .12 + q * (1 - (2 * k - 1) ** 2)) for k in t]
    shape = s.Polygon([(c - h, y0), (c + h, y0), *head(.2)])
    w.relief("sash", shape.difference(s.box(c - h + .15, y0 + .17, c + h - .15, y1 - .16)), -.1, -.04, "holes")
    flat(w, "glass", c - h + .15, c + h - .15, y0 + .17, y1 - .16, -.1)
    flat(w, "sash", c - h + .15, c + h - .15, 1.93, 2.02, -.05)
    for x in (-.1, .1):
        flat(w, "sash", c + x - .018, c + x + .018, 2.02, y1 - .16, -.07)
    flat(w, "sash", c - h + .15, c + h - .15, 2.22, 2.26, -.065)
    w.reveal(BRICK, shape, -.1)
    w.box("dark", c - h - .1, c + h + .1, y0 - .1, y0, -.02, .1, (4,))
    return shape


def porthole(m, w, c, y=EAVES + .5, r=.3):
    """A round window that sticks out of the lead roof."""
    d = .1
    for q, z in ((r, d), (r * .82, d + .05)):
        disc = s.Point(c, y).buffer(q, quad_segs=5)
        w.relief("lead", disc.difference(s.Point(c, y).buffer(r * .6, quad_segs=5)), -.62 if q == r else d, z)
    w.relief("glass", s.Point(c, y).buffer(r * .62, quad_segs=5), d - .05, d - .05, "none")


def column(w, x, d, y0, y1, r=.155):
    """A fluted column with two plain bands on a tall base."""
    w.box(BRICK, x - .27, x + .27, -.6, y0, 0, d + .27, (4,))
    w.box(CLAY, x - .27, x + .27, y0, y0 + .14, 0, d + .27, (4,)); w.box(CLAY, x - .23, x + .23, y0 + .14, y0 + .42, 0, d + .23, (4,))
    w.box(CLAY, x - .26, x + .26, y0 + .42, y0 + .5, 0, d + .26, (4,))
    y = y0 + .5
    w.lathe(CLAY, x, d, [(r * 1.3, y), (r * 1.3, y + .07), (r * 1.05, y + .1)], 12)
    t = np.linspace(y + .1, y1 - .2, 6)
    for i, (p, q) in enumerate(zip(t, t[1:])):
        w.lathe(CLAY, x, d, [(r, p), (r * .97, q)] if i % 2 == 0 else [(r * 1.0, p), (r * 1.08, p + .01), (r * 1.08, q - .01), (r, q)], 10, i % 2 == 0)
    w.lathe(CLAY, x, d, [(r * .97, y1 - .2), (r * 1.05, y1 - .15), (r * 1.35, y1 - .08)], 12)
    w.box(CLAY, x - .23, x + .23, y1 - .08, y1, d - .23, d + .23)


def portal(m, w, c, sill, d=.4):
    """The terracotta doorway between two columns, with a heavy cornice. Returns the opening."""
    door = s.box(c - .47, sill, c + .47, 2.55)
    flat(w, "door", c - .47, c + .47, sill, 2.55, -.12)
    flat(w, "dark", c - .012, c + .012, sill, 2.55, -.105)
    for q in (-.24, .24):
        for y0, y1 in ((1.78, 2.2), (1.28, 1.66)):
            flat(w, "dark", c + q - .12, c + q + .12, y0, y1, -.1)
        flat(w, "lead", c + q - .14, c + q + .14, sill + .15, sill + .7, -.105)
    w.reveal(CLAY, door, -.12, .1)
    w.relief(CLAY, s.box(c - .72, .3, c + .72, 3.1).difference(door), 0, .1)
    for q in (-1, 1):                                  # blocks up the jambs
        for y in (.75, 1.35, 1.95):
            a, b = sorted((c + q * .47, c + q * .74))
            w.box(CLAY, a, b, y, y + .3, .1, .15, (4,))
        column(w, c + q * .88, d, .32, 3.1)
    w.relief(CLAY, s.box(c - .56, 2.62, c + .56, 2.98).difference(s.box(c - .48, 2.68, c + .48, 2.92)), .1, .16)
    w.box(CLAY, c - 1.08, c + 1.08, 3.1, 3.45, 0, d + .17, (4,))
    w.row(CLAY, c - 1.0, c + 1.0, .36, .2, 3.14, 3.2, d + .17, d + .2)
    w.sweep(CLAY, [(0, 3.45), (d + .22, 3.47), (d + .24, 3.55), (d + .46, 3.62), (d + .5, 3.7), (d + .54, 3.8), (0, 3.82)], c - 1.38, c + 1.38)
    w.box(BRICK, c - .98, c + .98, 3.8, 4.12, 0, d + .1, (4,))
    return door


def south_gable(m, w):
    """A curved gable with a raised middle and a brick coping."""
    c, L = HALF, 2 * HALF
    t = np.linspace(0, np.pi / 2, 9)
    half = [(.52, TOP), (.52, TOP - .3), *[(.52 + (HALF - .27 - .52) * np.sin(q), SHOULDER + .08 + (TOP - .3 - SHOULDER - .08) * np.cos(q)) for q in t[1:]], (HALF, SHOULDER + .08)]
    pts = [(c + x, y) for x, y in half][::-1] + [(c - x, y) for x, y in half]
    shape = s.Polygon([(L, EAVES - .5), *pts, (0, EAVES - .5)])
    core = s.Polygon([(L + 1, EAVES - 2), *[(min(max(x, -1), L + 1), y) for x, y in pts], (-1, EAVES - 2)]).buffer(-.17, join_style="mitre")
    edge = shape.difference(core).intersection(s.box(-1, SHOULDER - .2, 9, 9))
    hole = s.Point(c, 4.72).buffer(.18, quad_segs=5)
    rim = s.Point(c, 4.72).buffer(.24, quad_segs=5)
    w.relief(BRICK, shape.difference(rim), -.35, 0)
    w.relief(CLAY, edge, -.35, .05)
    w.relief("sash", rim.difference(hole), -.06, .02)
    w.relief("dark", hole, -.06, -.06, "none")
    back = m.front((HALF, SOUTH + .35), (-HALF, SOUTH + .35))
    back.relief(BRICK, s.Polygon([(L - x, y) for x, y in shape.exterior.coords]), 0, 0, "none")


def north_gable(m, w):
    """A square middle with a cornice and two carved scrolls."""
    c, L = HALF, 2 * HALF
    hole, rim, big = (s.Point(c, 4.82).buffer(r, quad_segs=6) for r in (.2, .27, .4))
    mid = s.box(c - 1.0, EAVES - .5, c + 1.0, TOP - .1)
    w.relief(BRICK, mid.difference(big), 0, .05)
    w.relief(CLAY, big.difference(rim), 0, .12); w.relief("sash", rim.difference(hole), 0, .06); w.relief("glass", hole, 0, 0, "none")
    for q in (-1, 1):
        a, b = sorted((c + q * .4, c + q * 1.0))
        w.box(CLAY, a, b, 4.76, 4.9, .05, .065, (4,))
    w.box(CLAY, c - 1.02, c + 1.02, TOP - .42, TOP - .16, 0, .08, (4,))
    for k in range(5):
        w.bump(CLAY, c - .72 + k * .36, TOP - .29, .08, .08, .05, 6)
    m.block(CLAY, -1.08, NORTH - .42, 1.08, NORTH + .14, TOP - .16, TOP - .06, bottom=True)
    m.block(CLAY, -1.18, NORTH - .47, 1.18, NORTH + .24, TOP - .06, TOP + .06, bottom=True)
    m.block(BRICK, -1.0, NORTH - .35, 1.0, NORTH - .02, EAVES, TOP - .16)
    back = m.front((-HALF, NORTH - .33), (HALF, NORTH - .33))
    for q in (-1, 1):
        x = lambda k: c + q * k
        t = np.linspace(0, 1, 8)
        curve = [(1.38 + .28 * k, SHOULDER + .02 + .5 * (1 - k) ** 2.2) for k in t]
        wing = s.Polygon([(x(1.0), EAVES - .5), (x(HALF), EAVES - .5), (x(HALF), SHOULDER), (x(1.0), SHOULDER)])
        w.relief(BRICK, wing, 0, 0, "none")
        carve = s.Polygon([(x(1.0), SHOULDER - .05), (x(HALF), SHOULDER - .05), (x(HALF), SHOULDER + .04), *[(x(k), y) for k, y in curve[::-1]], (x(1.3), 5.46), (x(1.0), 5.46)])
        w.relief(CLAY, carve, -.33, .06)
        back.relief(CLAY, s.Polygon([(L - i, y) for i, y in carve.exterior.coords]), 0, 0, "none")
        w.relief(CLAY, s.Point(x(1.2), 5.33).buffer(.17, quad_segs=4), .06, .13); w.relief(CLAY, s.Point(x(1.2), 5.33).buffer(.08, quad_segs=3), .13, .17)
        for k, y, r in ((1.12, 5.02, .1), (1.3, 5.0, .08), (1.16, 5.16, .07)):
            w.bump(CLAY, x(k), y, r, .06, .06)
        a, b = sorted((q * 1.0, q * HALF))
        m.block(BRICK, a, NORTH - .33, b, NORTH - .005, EAVES, SHOULDER)


def finial(m, top):
    """An iron cage, a mast and the golden comet of 1066 as a vane."""
    for k in range(4):
        q = k * np.pi / 2 + np.pi / 4
        path = [(.42, 0), (.3, .25), (.31, .5), (.27, .68), (.14, .82), (.03, .86)]
        for (r0, y0), (r1, y1) in zip(path, path[1:]):
            a, b = (m.p(r * np.sin(q), r * np.cos(q), top + y - .06) for r, y in ((r0, y0), (r1, y1)))
            m.beam("dark", a, b, .08, .08, [np.sin(q + 1.57), 0, -np.cos(q + 1.57)])
        m.ball("gold", .46 * np.sin(q), .46 * np.cos(q), top + .1, .07, 6, 4)
        m.lathe("dark", .46 * np.sin(q), .46 * np.cos(q), [(.05, top - .1), (.05, top + .05)], 5)
    ring = [(.34 * np.sin(q), .34 * np.cos(q)) for q in np.arange(8) * np.pi / 4]
    for a, b in zip(ring, [*ring[1:], ring[0]]):
        m.beam("dark", m.p(*a, top + .44), m.p(*b, top + .44), .06, .06, [0, 1, 0])
    m.lathe("dark", 0, 0, [(.06, top - .1), (.06, top + .85), (.13, top + .95), (.05, top + 1.1), (.05, top + 1.25), (.09, top + 1.32), (.05, top + 1.4), (.05, top + 3.55), (0, top + 3.6)], 6)
    y = top + 2.75
    w = m.front((-1, -.05), (1, -.05)); e = m.front((1, .05), (-1, .05))
    for f, k in ((w, 1), (e, -1)):
        f.relief("gold", s.Point(1, y).buffer(.17, quad_segs=3), -.05, .02)
        for i in range(4):
            a = s.Polygon([(1 + k * .1, y - .12 + i * .07), (1 + k * (.62 - .04 * i), y - .02 + i * .055), (1 + k * .1, y - .06 + i * .07)])
            f.relief("gold", a, 0, .0, "none")


def build():
    m = Site(MATERIALS, POINT, ORIGIN, ANGLE)
    n = len(PLAN)
    side = m.sides(PLAN)
    for i, w in enumerate(side):
        a, b = PLAN[i], PLAN[(i + 1) % n]
        ends = {(HALF, NORTH): "north", (-HALF, SOUTH): "south"}
        holes = []
        if a in ends:
            holes = [portal(m, w, HALF, NORTH_SILL if a[1] == NORTH else SOUTH_SILL)]
        elif abs(w.length - 2 * RADIUS * np.sin(np.radians((180 - 2 * a0) / 8))) < .02:
            holes = [window(w, w.length / 2)]
            porthole(m, w, w.length / 2)
            w.relief(BRICK, s.Polygon([(w.length / 2 - .5, 2.52), *[(w.length / 2 - .5 + k / 8, 2.52 + .2 * (1 - (k / 4 - 1) ** 2)) for k in range(1, 8)], (w.length / 2 + .5, 2.52),
                                               (w.length / 2 + .62, 2.72), *[(w.length / 2 + .62 - k * 1.24 / 8, 2.72 + .22 * (1 - (k / 4 - 1) ** 2)) for k in range(1, 8)], (w.length / 2 - .62, 2.72)]), 0, .035)
        else:
            porthole(m, w, w.length * .5)
        cut(w, BRICK, DEEP, EAVES, holes)
    m.sweep("lead", PLAN, [(0, STRING - .08), (.07, STRING - .06), (.1, STRING), (.1, STRING + .05), (0, STRING + .1)])
    m.sweep(BRICK, PLAN, [(0, STRING - .24), (.04, STRING - .24), (.04, STRING - .14), (.07, STRING - .14), (.07, STRING - .06)])
    m.sweep("lead", PLAN, [(0, EAVES - .1), (.1, EAVES - .08), (.12, EAVES), (0, EAVES + .03)], False)      # not across the south gable
    for part in (PLAN[:7], PLAN[7:]):                  # the plinth stops at the doors
        m.sweep(BRICK, part, [(.05, DEEP), (.05, LEDGE - .03), (0, LEDGE + .02)], False)
    # The curved lead roofs: two half rings round the drum and a barrel over each arm.
    for q in (1, -1):
        ring = [(q * u, v) for u, v in LOBE]
        ring = ring[::-1] if q > 0 else ring
        fine = []
        for a, b in zip(ring, ring[1:]):
            fine += [tuple(np.array(a) + (np.array(b) - a) * k / 4) for k in range(4)]
        fine.append(ring[-1])
        rows = [[tuple(np.array(p) * (1 + d / RADIUS)) for p in fine] for d, _ in ROOF]
        for i in range(len(ROOF) - 1):
            for k in range(len(fine) - 1):
                y0, y1 = ROOF[i][1], ROOF[i + 1][1]
                m.face("lead", (*rows[i][k], y0), (*rows[i][k + 1], y0), (*rows[i + 1][k + 1], y1), (*rows[i + 1][k], y1))
        for k in [j for j in range(1, len(fine) - 1) if j % 4 != 2]:
            t = np.array([-fine[k][1], fine[k][0]]) / np.linalg.norm(fine[k])
            r = [[m.p(*(np.array(rows[i][k]) + e * t + o * np.array(fine[k]) / RADIUS), y + (o if i > 1 else 0)) for e, o in ((-.035, -.005), (0, .045), (.035, -.005))] for i, (_, y) in enumerate(ROOF)]
            m.roll("lead", r)
    prof = [(HALF + d, y) for d, y in ROOF]
    for v0, v1 in ((SOUTH + .34, -RADIUS * .7), (RADIUS * .7, NORTH - .34)):
        for q in (1, -1):
            for (u0, y0), (u1, y1) in zip(prof, prof[1:]):
                f = [(q * u0, v0, y0), (q * u0, v1, y0), (q * u1, v1, y1), (q * u1, v0, y1)]
                m.face("lead", *(f if q > 0 else f[::-1]))
            for v in np.linspace(v0, v1, 6)[1:-1]:
                r = [[m.p(q * (u + o), v + e, y + (o if i > 1 else 0)) for e, o in ((-.035 * q, 0), (0, .045), (.035 * q, 0))] for i, (u, y) in enumerate(prof)]
                m.roll("lead", r)
        m.deck("lead", s.box(-prof[-1][0], v0, prof[-1][0], v1), prof[-1][1])
        m.block("lead", -.95, v0, .95, v1, prof[-1][1], prof[-1][1] + .08)
    # The dome.
    m.lathe("lead", 0, 0, [(DOME - .06, EAVES + .7), (DOME - .06, SPRING + .1), (DOME + .04, SPRING + .1)], 32)
    c = 7.8 - DOME
    rows = [(DOME + .04, SPRING + .1), (DOME + .04, SPRING + .2)] + [(DOME * np.cos(q), c + DOME * np.sin(q)) for q in np.linspace(.13, 1.42, 9)]
    m.lathe("lead", 0, 0, rows + [(0, 7.8)], 32)
    for k in range(32):
        a = k * np.pi / 16
        at = lambda r, y, e: m.p(r * np.cos(a) - e * np.sin(a), r * np.sin(a) + e * np.cos(a), y)
        m.roll("lead", [[at(r - .005, y, -.03), at(r + .05, y, 0), at(r - .005, y, .03)] for r, y in rows[1:]])
    finial(m, 7.8)
    w = {tuple(PLAN[i]): side[i] for i in range(n)}
    south_gable(m, w[(-HALF, SOUTH)]); north_gable(m, w[(HALF, NORTH)])
    # Two rounded steps at the north door and one slab at the south.
    for r, y in ((1.5, .06), (1.1, .28)):
        t = np.linspace(0, np.pi, 9)
        m.extrude("door", s.Polygon([(r * np.cos(q), NORTH + .1 + (r * .72) * np.sin(q)) for q in t]), -1, y)
    m.block("door", -.6, NORTH - .1, .6, NORTH + .45, -1, NORTH_SILL)
    m.block("door", -.6, SOUTH - .7, .6, SOUTH + .1, -1, SOUTH_SILL)
    # Lanterns on the walls beside the doors.
    for u, v, q in ((-HALF, NORTH - .9, -1), (HALF, SOUTH + .9, 1), (HALF, NORTH - .9, 1)):
        x = u + q * .5
        m.beam("dark", m.p(u, v, 2.95), m.p(x, v, 2.85), .08, .08, [0, 0, 1])
        m.lathe("glass", x, v, [(.1, 2.2), (.17, 2.6)], 6); m.lathe("dark", x, v, [(0, 2.16), (.11, 2.2)], 6)
        m.lathe("dark", x, v, [(.2, 2.58), (.2, 2.62), (.08, 2.8), (.08, 2.9), (0, 2.98)], 6)
    m.lathe("dark", RADIUS * .47 + .12, -RADIUS * .88 - .12, [(.06, DEEP), (.06, EAVES)], 6)
    m.lathe("dark", -RADIUS * .47 - .12, RADIUS * .88 + .12, [(.06, DEEP), (.06, EAVES)], 6)
    return m


def far():
    m = Site(FAR, POINT, ORIGIN, ANGLE)
    m.extrude(BRICK, s.Polygon(PLAN), DEEP, EAVES, "lead", True)
    side = m.sides(PLAN)
    for i, w in enumerate(side):
        flat(w, "lead", 0, w.length, STRING - .08, STRING + .06, .05); flat(w, "lead", 0, w.length, EAVES - .1, EAVES, .05)
        c = w.length / 2
        if abs(w.length - 2 * HALF) < .01:
            flat(w, CLAY, c - .8, c + .8, .3, 3.1, .05); flat(w, "door", c - .47, c + .47, .2, 2.55, .08)
            for q in (-.88, .88):
                w.box(CLAY, c + q - .25, c + q + .25, -1, 3.1, 0, .6)
            w.box(CLAY, c - 1.3, c + 1.3, 3.1, 3.8, 0, .8)
        elif abs(w.length - 2 * RADIUS * np.sin(np.radians((180 - 2 * a0) / 8))) < .02:
            flat(w, "sash", c - .46, c + .46, .82, 2.72, .03); flat(w, "pane", c - .31, c + .31, 1.0, 2.46, .05)
    for q in (1, -1):
        ring = [(q * u, v) for u, v in LOBE][::q * -1]
        for i in range(0, len(ROOF) - 1, 2):
            (d0, y0), (d1, y1) = ROOF[i], ROOF[i + 2]
            for a, b in zip(ring, ring[1:]):
                f = lambda p, d: tuple(np.array(p) * (1 + d / RADIUS))
                m.face("lead", (*f(a, d0), y0), (*f(b, d0), y0), (*f(b, d1), y1), (*f(a, d1), y1))
    y = ROOF[-1][1]
    for v0, v1 in ((SOUTH + .3, 0), (0, NORTH - .3)):
        for q in (1, -1):
            f = [(q * HALF, v0, EAVES), (q * HALF, v1, EAVES), (q * (HALF - .2), v1, y - .2), (q * (HALF - .2), v0, y - .2)]
            g = [(q * (HALF - .2), v0, y - .2), (q * (HALF - .2), v1, y - .2), (q * .95, v1, y), (q * .95, v0, y)]
            for k in (f, g):
                m.face("lead", *(k if q > 0 else k[::-1]))
        m.deck("lead", s.box(-.95, v0, .95, v1), y)
    for v0, v1, pts in ((SOUTH, SOUTH + .5, [(-HALF, EAVES), (HALF, EAVES), (HALF, 4.96), (1.3, 5.2), (.52, 5.46), (.52, TOP), (-.52, TOP), (-.52, 5.46), (-1.3, 5.2), (-HALF, 4.96)]),
                        (NORTH - .5, NORTH, [(-HALF, EAVES), (HALF, EAVES), (HALF, 4.9), (1.35, 4.95), (1.1, 5.4), (1.1, TOP), (-1.1, TOP), (-1.1, 5.4), (-1.35, 4.95), (-HALF, 4.9)])):
        a, b = m.front((-3, v0), (3, v0)), m.front((3, v1), (-3, v1))
        a.relief(BRICK, s.Polygon([(u + 3, h) for u, h in pts]), -.5, 0); b.relief(BRICK, s.Polygon([(3 - u, h) for u, h in pts]), 0, 0, "none")
        w = a if v0 == SOUTH else b
        flat(w, "dark", 2.8, 3.2, 4.6, 5.0, .03)
        if v0 != SOUTH:
            flat(w, CLAY, 1.9, 4.1, TOP - .42, TOP, .04)
    m.lathe("lead", 0, 0, [(DOME, EAVES + .7), (DOME, 5.1), (2.85, 5.9), (2.35, 6.75), (1.5, 7.45), (0, 7.85)], 14)
    m.lathe("dark", 0, 0, [(.42, 7.7), (.3, 8.5), (.25, 8.8), (.25, 11.3), (0, 11.4)], 4)
    return m


if __name__ == "__main__":
    here = Path(__file__).with_suffix("")
    for m, end in ((build(), ".glb"), (far(), "-far.glb")):
        for parts in m.tris.values():
            for t in parts:
                t[..., 1] *= TALLER
        m.save(f"{here}{end}")
