"""Flamsteed House with its two summerhouses, the terrace wall and the time ball.
OSM way/268533444 v16 and way/268533443 v9. u runs east along the north front, v runs north.
Heights and the widths of the blocks come from cameras solved from photos 04, 12, 16 and 17, on the outline of OSM.
y = 0 is the yard at the foot of the east summerhouse, 47.45 m above sea level in the 1 m LiDAR survey."""
from pathlib import Path

import numpy as np
import shapely as s
from parts import Site, cut, flat, sash

POINT, ORIGIN, ANGLE = (538865, 177338), (538850, 177336), 14.9

# Everything that depends on the ground. Heights are above the yard.
DEEP = -8                      # bottom of all walls. The hill falls to 5 m below the yard in the west.
SUMMERHOUSE_EAST = 0           # foot of the quoins of the east summerhouse, in the yard
SUMMERHOUSE_WEST = 0           # foot of the quoins of the west summerhouse
TERRACE = -.1                  # floor of the terrace behind its wall, nearly level with the yard. The hill below it is 2.8 m lower.
TERRACE_WALL = 1.05            # top of the wall along the north terrace, about 1 m above its floor
FRONT_DOOR = .7                # sill of the east door, four steps above the yard
PORCH_DOOR = .6                # sill of the porch door, four steps above the yard
PLINTH = (.5, .87)             # white band round the brown block, at the level of its floor
BASEMENT = (-1.75, .1)         # basement windows in the west wall, where the ground is 3 m below the yard
RAILING = 0                    # foot of the railings in front of the east door

RED, BRIGHT, STOCK = "brick:red", "brick:bright", "brick:stock"   # the viewer draws its brick on everything called brick
MATERIALS = {RED: (0x8C6D59, 0, .9), BRIGHT: (0xA57866, 0, .9), STOCK: (0x8E7F69, 0, .9), "stucco": (0xF3EDE2, 0, .8), "glass": (0x4A555E, .5, .15),
             "lead": (0x9A9FA5, .1, .6), "ball": (0xC4202A, .1, .45), "dark": (0x24262A, .1, .6)}
FAR = {**MATERIALS, "pane": (0x5F666B, 0, .5)}

WEST, EAST, NORTH = -4.15, 6.9, 9.9
CUT = (EAST - WEST) * (1 - 2 ** -.5)             # the cut corners make seven sides of a regular octagon
SOUTH = NORTH - (EAST - WEST)
OCTAGON = [(WEST, SOUTH + CUT), (WEST + CUT, SOUTH), (EAST - CUT, SOUTH), (EAST, SOUTH + CUT), (EAST, NORTH), (WEST, NORTH)]
MID = (WEST + EAST) / 2
BAND, BRICK, ROOF, RAIL = (3.63, 3.96), 9.88, 10.6, 11.52
CAP = 4.96                                             # top of the low walls beside the centre
BLOCK, BLOCK_ROOF = 5.12, 4.75
FRONT = 9.5                                            # the north wall of the low parts
PORCH = (10.15, 5.4)
SE, SW = (10.7, -9.2), (-13.4, -9.2)
SUMMER = [((12.15, 9.2, 16.5, 13.75), SUMMERHOUSE_EAST), ((-13.55, 9.5, -9.2, 13.95), SUMMERHOUSE_WEST)]
TURRETS = [(4.6, 7.55, 6.87, 9.85), (-4.12, 7.55, -1.85, 9.85)]
TURRET_TOP = 13.44
MAIN = [(0, 9.86), (.09, 9.86), (.09, 9.98), (.05, 9.98), (.05, 10.2), (.16, 10.22), (.22, 10.34), (.46, 10.42), (.5, 10.6), (0, 10.62)]
DOME = [(2.42, 0), (2.12, .05), (1.86, .28), (1.75, .6), (1.6, 1.0), (1.36, 1.46), (1.05, 1.84), (.7, 2.15), (.27, 2.4)]
SMALL = [(1.42, 0), (1.12, .06), (1.0, .2), (.94, .4), (.84, .66), (.68, .9), (.45, 1.1), (.16, 1.22)]
# The outside of a scroll: distance from the centre block and height.
CURVE = [(2.95, 5.3), (2.95, 5.62), (2.82, 5.93), (2.6, 6.1), (2.2, 6.32), (1.72, 6.55), (1.4, 6.8), (1.1, 7.15), (.85, 7.6), (.65, 8.1), (.55, 8.6)]


def box_ring(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def tall(w, c, half, y0, y1, frame, d=-.22):
    """A tall window of the Octagon Room: two lights and a transom in a wide stone frame."""
    shape = s.box(c - half, y0, c + half, y1)
    flat(w, "glass", c - half, c + half, y0, y1, d)
    bars = [(c - half, c - half + .09, y0, y1), (c + half - .09, c + half, y0, y1), (c - .13, c + .13, y0, y1)]
    m = y0 + (y1 - y0) * .53
    for x0, x1 in ((c - half + .09, c - .13), (c + .13, c + half - .09)):
        bars += [(x0, x1, y0, y0 + .07), (x0, x1, y1 - .07, y1), (x0, x1, m - .07, m + .07)]
        for k in (1, 2):                               # a few lines for the leading
            x = x0 + (x1 - x0) * k / 3
            flat(w, "dark", x - .012, x + .012, y0 + .07, y1 - .07, d + .012)
        for y in np.linspace(y0, y1, 13)[1:-1]:
            flat(w, "dark", x0, x1, y - .012, y + .012, d + .014)
    for q in bars:
        flat(w, "stucco", *q, d + .08)
    w.reveal("stucco", shape, d, .1)
    outer = s.box(c - half - frame, y0 - .02, c + half + frame, y1 + frame)
    w.relief("stucco", outer.difference(shape), 0, .1)
    w.box("stucco", c - half - frame - .1, c + half + frame + .1, y1 + frame - .2, y1 + frame + .08, 0, .14)
    w.box("stucco", c - half - frame - .06, c + half + frame + .06, y0 - .24, y0 - .02, 0, .17)
    return shape


def framed(w, c, half, y0, y1, frame=.2, **k):
    """A sash window in a white frame."""
    shape = sash(w, c, half, y0, y1, reveal="stucco", sill=False, **k)
    w.surround("stucco", shape, frame, 0, .07, False)
    w.box("stucco", c - half - frame - .04, c + half + frame + .04, y1 + frame, y1 + frame + .07, 0, .11)
    return shape


def arched(w, c, y0=1.25, y1=3.3, half=1.25, rise=.75):
    """A window of three sashes under a flat brick arch, in the south wall."""
    t = np.linspace(0, 1, 9)
    head = [(c + half * (1 - 2 * q), y1 + rise * (1 - (2 * q - 1) ** 2) ** .75) for q in t]
    shape = s.Polygon([(c - half, y0), (c + half, y0), *head])
    w.relief(STOCK, s.Polygon([(c + half, y1), *head[1:-1], (c - half, y1)]), -.12, -.12, "none")
    for x, h, n in ((c - .9, .3, 2), (c, .47, 3), (c + .9, .3, 2)):
        sash(w, x, h, y0 + .05, y1 - .05, n, 4, -.14, reveal=None, sill=False)
    for x0, x1 in ((c - half, c - 1.2), (c - .6, c - .47), (c + .47, c + .6), (c + 1.2, c + half)):
        flat(w, "stucco", x0, x1, y0, y1, -.06)
    flat(w, "stucco", c - half, c + half, y1 - .05, y1 + .05, -.05)
    w.box("stucco", c - half - .05, c + half + .05, y0 - .12, y0 + .05, -.14, .08, (4,))
    w.reveal(STOCK, shape, -.14)
    ring = shape.buffer(.22, join_style="mitre").difference(shape).intersection(s.box(c - 3, y1, c + 3, 9))
    w.relief(RED, ring, .012, .012, "none")
    return shape


def summerhouse(m, box, foot, west):
    ring, (u0, v0, u1, v1) = box_ring(*box), box
    S, E, N, W = m.sides(ring)
    c, y = (u1 - u0) / 2, foot
    small = lambda w, x=c: sash(w, x, .48, y + 3.68, y + 4.34, 3, 2, reveal=BRIGHT)
    big = lambda w, x=c: sash(w, x, .48, y + .92, y + 2.5, 3, 4, reveal=BRIGHT)
    holes = {k: [] for k in "SENW"}
    holes["N"] = [small(N), big(N)]
    if west:
        holes["E"], holes["W"], door = [small(E)], [small(W), big(W)], E
    else:
        holes["E"], holes["W"], door = [small(E), big(E)], [small(W)], W
        # The bricked up opening in the south wall.
        flat(S, "stucco", c - .42, c + .42, y + .95, y + 2.6, .02)
        S.box("stucco", c - .5, c + .5, y + .85, y + .95, 0, .08)
    q = s.box(c - .45, y, c + .45, y + 2.35)
    flat(door, "dark", c - .45, c + .45, y, y + 2.35, -.2)
    door.reveal(BRIGHT, q, -.2)
    holes["E" if west else "W"].append(q)
    for w, k in ((S, "S"), (E, "E"), (N, "N"), (W, "W")):
        cut(w, BRIGHT, y, y + 4.95, holes[k])
    m.extrude(STOCK, s.box(u0 - .04, v0 - .04, u1 + .04, v1 + .04), DEEP, y)
    for i in range(4):
        m.quoins("stucco", ring[i - 1], ring[i], ring[(i + 1) % 4], y, y + 2.88)
        m.quoins("stucco", ring[i - 1], ring[i], ring[(i + 1) % 4], y + 3.18, y + 4.92)
    m.band("stucco", ring, y + 2.88, y + 3.18, .07)
    if not west:
        m.band("stucco", ring[:3], y - .1, y + .22, .09, False)
    m.sweep("stucco", ring, [(0, y + 4.86), (.06, y + 4.88), (.06, y + 5.0), (.2, y + 5.06), (.2, y + 5.14), (0, y + 5.14)])
    for w in (S, E, N, W):
        w.row("stucco", -.1, w.length + .1, .3, .13, y + 5.0, y + 5.1, .05, .17)
    m.sweep("lead", ring, [(0, y + 5.14), (.27, y + 5.14), (.27, y + 5.24), (.2, y + 5.26)])
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    m.bell("lead", cu, cv, DOME, y + 5.22, (-1.5, -.9, -.3, .3, .9, 1.5))
    top = y + 7.6
    m.block("lead", cu - .27, cv - .27, cu + .27, cv + .27, top - .1, top + .55)
    m.lathe("lead", cu, cv, [(.36, top + .5), (.36, top + .6), (.2, top + .72), (.1, top + .95), (.12, top + 1.08)], 10)
    m.ball("lead", cu, cv, top + 1.27, .25)


def turret(m, box, east):
    ring, (u0, v0, u1, v1) = box_ring(*box), box
    S, E, N, W = m.sides(ring)
    out, inner = (E, W) if east else (W, E)
    c = (u1 - u0) / 2
    for w in (N, out):
        half = .3
        hole = sash(w, w.length / 2, half, 12.12, 13.12, 1, 1, -.12, reveal="stucco", sill=False, frame=.04)
        cut(w, STOCK, ROOF - .05, TURRET_TOP, [hole])
        w.surround("stucco", hole, .1, 0, .05, False)
        w.box("stucco", w.length / 2 - .42, w.length / 2 + .42, 12.02, 12.12, 0, .07, (4,))
    for w in (S, inner):                               # white boards
        cut(w, "stucco", ROOF - .05, TURRET_TOP)
        for y in np.arange(ROOF + .1, TURRET_TOP - .15, .2):
            w.sweep("stucco", [(0, y), (.035, y), (0, y + .2)], .25, w.length - .02, False)
    for i, k in ((2, ()), (3, ()), (1 if east else 0, (0,) if east else (1,))):
        m.quoins("stucco", ring[i - 1], ring[i], ring[(i + 1) % 4], ROOF, TURRET_TOP, .62, .42, .29, .05, k)
    m.sweep("stucco", ring, [(0, 13.4), (.05, 13.42), (.05, 13.54), (.16, 13.6), (.3, 13.66), (.33, 13.74)])
    m.sweep("lead", ring, [(.33, 13.74), (.35, 13.8), (.26, 13.82)])
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    m.bell("lead", cu, cv, SMALL, 13.8, (-.6, 0, .6), .035)
    if not east:
        m.lathe("lead", cu, cv, [(.24, 14.95), (.24, 15.08), (.1, 15.2), (.07, 15.45)], 8)
        m.ball("lead", cu, cv, 15.68, .23)
        return
    # The time ball, dropped, on its square mast with the points of the compass and the vane.
    a = .13
    m.block("dark", cu - a, cv - a, cu + a, cv + a, 14.9, 19.35)
    t = [(.12, 15.13), (.32, 15.2), (.46, 15.3), (.48, 15.38), (.45, 15.4)]
    m.lathe("ball", cu, cv, t + [(.76 * np.cos(q), 16.02 + .76 * np.sin(q)) for q in np.linspace(-.85, np.pi / 2 - .15, 9)], 20)
    m.lathe("dark", cu, cv, [(.2, 19.3), (.24, 19.38), (.24, 19.52), (.1, 19.6), (0, 19.62)], 8)
    E0 = np.array([*m.xy((cu, cv))])
    for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):       # true north, east, south and west
        d, n = np.array(d, float), np.array([-d[1], d[0]])
        at = lambda r, x, h: np.array([*(E0 + d * r + n * x), 0])[[0, 2, 1]] * [1, 1, -1] + [0, h, 0]
        m.hexa("dark", [at(.1, -.12, 19.36), at(1.2, -.03, 19.4), at(1.2, .03, 19.4), at(.1, .12, 19.36),
                        at(.1, -.12, 19.54), at(1.2, -.03, 19.47), at(1.2, .03, 19.47), at(.1, .12, 19.54)])
        m.hexa("stucco", [at(1.2, -.04, 19.4), at(1.4, -.04, 19.4), at(1.4, .04, 19.4), at(1.2, .04, 19.4),
                         at(1.2, -.04, 19.52), at(1.4, -.04, 19.52), at(1.4, .04, 19.52), at(1.2, .04, 19.52)])
    m.lathe("dark", cu, cv, [(.05, 19.6), (.05, 21.3), (0, 21.36)], 6)
    y = 21.08                                          # the arrow points east, away from a west wind
    m.block("dark", cu - .75, cv - .05, cu + 1.05, cv + .05, y - .05, y + .05, bottom=True)
    w = m.front((cu - 2, cv), (cu + 2, cv))
    fan = s.Polygon([(1.0, y), (1.25, y - .2), (1.62, y - .2), (1.5, y), (1.62, y + .2), (1.25, y + .2)])
    w.relief("dark", fan, -.05, .05)
    w.m.face("dark", *[(cu - 2 + x, cv + .05, h) for x, h in ((1.62, y - .2), (1.25, y - .2), (1.0, y))])
    w.m.face("dark", *[(cu - 2 + x, cv + .05, h) for x, h in ((1.0, y), (1.25, y + .2), (1.62, y + .2), (1.5, y))])
    w.m.face("dark", *[(cu - 2 + x, cv + .05, h) for x, h in ((1.5, y), (1.62, y - .2), (1.0, y))])


def scroll(m, east):
    """The curved wall with a volute, between the centre block and the low wall."""
    x = EAST if east else WEST
    # w runs from the west end to the east seen from the north, so mirror one side.
    w = m.front((x + 4, FRONT), (x, FRONT)) if east else m.front((x, FRONT), (x - 4, FRONT))
    at = (lambda d, h: (4 - d, h)) if east else (lambda d, h: (d, h))
    out = s.LineString([at(*q) for q in CURVE])
    under = s.Polygon([at(0, CAP), at(2.4, CAP), *[at(*q) for q in CURVE], at(0, 8.6)])
    edge = out.buffer(.3).intersection(under)
    for g in s.get_parts(under.difference(edge).buffer(-.001)):
        if g.area > .2:
            w.relief(RED, g, 0, 0, "none")
    w.relief("stucco", edge, 0, .1, "all")
    back = under.simplify(.03)
    w.relief("stucco", back, -.55, -.55, "none")
    f = m.tris["stucco"].pop(); m.tris["stucco"].append(f[:, ::-1])
    c = [at(*q) for q in CURVE]                        # the lead on top of the curve
    for a, b in zip(c, c[1:]):
        q = [w.at(*a, .12), w.at(*b, .12), w.at(*b, -.55), w.at(*a, -.55)]
        t = np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]])
        m.add("lead", t[:, ::-1] if np.cross(t[0, 1] - t[0, 0], t[0, 2] - t[0, 0])[1] < 0 else t)
    for q, r, dep in ((at(2.42, 5.52), .55, .14), (at(2.42, 5.52), .4, .2), (at(2.42, 5.52), .17, .26), (at(.42, 8.82), .27, .14), (at(.42, 8.82), .12, .2)):
        w.relief("stucco", s.Point(q).buffer(r, quad_segs=5 if r > .2 else 2), 0, dep)
    disc = s.Point(at(.42, 8.82)).buffer(.27, quad_segs=5)
    w.relief("lead", disc, -.55, 0, "all", False)


def low_wall(m, east):
    """The wall under a scroll and the link to the summerhouse, on the terrace side."""
    x, end = (EAST, 12.15) if east else (WEST, -9.2)
    pier = 10.0 if east else -7.3
    a, b = ((end, FRONT), (x, FRONT)) if east else ((x, FRONT), (end, FRONT))
    w = m.front(a, b)
    S = lambda u: (end - u) if east else (x - u)
    holes = [framed(w, S(7.95 if east else -5.4), .52, .95, 3.22)]
    if east:
        gate = s.box(S(11.6), TERRACE, S(10.45), 3.2)
        holes.append(gate)
        w.reveal("stucco", gate, -.4)
        w.surround("stucco", gate, .17, 0, .08, False)
        w.box("stucco", S(11.6) - .22, S(10.45) + .22, 3.37, 3.44, 0, .12)
    else:
        holes.append(framed(w, S(-8.4), .5, .95, 3.17))
    cut(w, RED, DEEP, CAP, holes)
    lo, hi = sorted((S(pier), S(x)))
    for y0, y1, d in ((BAND[0], BAND[0] + .1, .05), (BAND[0] + .1, BAND[1], .1), (CAP - .1, CAP, .1)):
        w.box("stucco", 0, w.length, y0, y1, 0, d, (4,))
    for c in (S(pier), S(x)):                          # the plain blocks above the band
        c0 = c if c == lo else c - .62
        w.box("stucco", c0, c0 + .62, BAND[1], CAP - .1, 0, .07)
    # Quoins on the bay below the band, on the terrace side only.
    n = 12
    for k in range(n):
        y0 = k * BAND[0] / n
        long = .62 if k % 2 else .42
        q = S(pier)
        w.box("stucco", *((q, q + long) if q == lo else (q - long, q)), y0, y0 + BAND[0] / n - .01, 0, .05, (4,))
    return w


def build():
    m = Site(MATERIALS, POINT, ORIGIN, ANGLE)
    centre, block = s.Polygon(OCTAGON), s.Polygon([SE, (SE[0], .75), (5.6, .75), (WEST, .75), (WEST, FRONT), (SW[0], FRONT), SW])
    # The Octagon Room.
    walls = m.sides(OCTAGON)                           # south-west, south, south-east, east, north, west
    for i, w in enumerate(walls):
        if i == 4:
            c = w.length / 2
            holes = [tall(w, c + q * 2.9, .5, 4.95, 9.3, .34) for q in (-1, 1)] + [tall(w, c, .88, 4.3, 9.3, .42)]
            holes += [framed(w, c + q * 2.9, .5, .95, 3.25) for q in (-1, 0, 1)]
            for q in (-1, 1):
                flat(w, "dark", c + q * 4.55 - .035, c + q * 4.55 + .035, 6.5, 8.05, .015)
            cut(w, RED, DEEP, BRICK, holes)
        else:
            c = 1.98 if i == 3 else w.length - 1.98 if i == 5 else w.length / 2
            cut(w, RED, -4, BRICK, [tall(w, c, .78, 4.87, 8.97, .42)])
    for i in range(6):
        a, b, c = OCTAGON[i - 1], OCTAGON[i], OCTAGON[(i + 1) % 6]
        m.quoins("stucco", a, b, c, BAND[1], BRICK - .02, .68, .45, .3, .06)
        if i in (4, 5):
            m.quoins("stucco", a, b, c, 0, BAND[0], .68, .45, .3, .06, (0,) if i == 4 else (1,))
    m.sweep("stucco", OCTAGON, [(0, BAND[0]), (.06, BAND[0]), (.06, BAND[0] + .1), (.12, BAND[0] + .12), (.12, BAND[1]), (0, BAND[1] + .02)])
    m.sweep("stucco", OCTAGON, MAIN)
    m.deck("lead", centre, ROOF)
    # The balustrade stands over the walls and stops at the turrets.
    post = lambda w, x: w.box("stucco", x - .15, x + .15, ROOF, RAIL + .03, -.29, .05)
    for i, (a, b, n) in enumerate([(OCTAGON[0], OCTAGON[1], 2), (OCTAGON[1], OCTAGON[2], 2), (OCTAGON[2], OCTAGON[3], 2), (OCTAGON[3], (EAST, 7.55), 2),
                                   ((4.6, NORTH), (-1.85, NORTH), 2), ((WEST, 7.55), OCTAGON[0], 2)]):
        w = m.front(a, b)
        for q in range(n):
            w.balustrade("stucco", q * w.length / n + .14, (q + 1) * w.length / n - .14, ROOF, RAIL, -.12, .3, .085)
        for q in range(n + 1):
            post(w, np.clip(q * w.length / n, .15, w.length - .15))
    for i, box in enumerate(TURRETS):
        turret(m, box, i == 0)
    m.lathe("lead", .3, 3.5, [(.05, ROOF), (.05, 15.2), (0, 15.25)], 6)
    # The balcony on the north side.
    n = walls[4]
    c = n.length / 2
    n.sweep("stucco", [(0, 3.7), (.35, 3.8), (.6, 3.95), (.78, 4.0), (.78, 4.16), (0, 4.16)], c - 1.62, c + 1.62)
    n.balustrade("stucco", c - 1.4, c + 1.4, 4.16, 4.98, .62, .24, .075)
    for q in (-1, 1):
        n.box("stucco", c + q * 1.47 - .1, c + q * 1.47 + .1, 4.16, 5.02, .5, .74)
        for d in (.12, .32):
            n.lathe("stucco", c + q * 1.47, d, [(.06, 4.16), (.075, 4.45), (.035, 4.7), (.06, 4.85)], 5)
        n.box("stucco", c + q * 1.47 - .1, c + q * 1.47 + .1, 4.85, 5.0, 0, .5)
    n.box("lead", c + 2.02, c + 2.12, 0, 10.1, 0, .12, (4,))          # rainwater pipes
    walls[3].box("lead", 5.0, 5.1, 6.5, 10.1, 0, .12, (4,))
    walls[2].box("lead", walls[2].length - .85, walls[2].length - .75, 5, 10.1, 0, .12, (4,))
    flat(walls[3], "dark", 6.27, 6.33, 8.2, 9.4, .015)
    # The tablet over the way in.
    e = walls[3]
    t = 4.33 - OCTAGON[3][1]
    flat(e, "dark", t - .42, t + .42, 2.95, 3.65, .1)
    e.relief("stucco", s.box(t - .62, 2.75, t + .62, 3.86).difference(s.box(t - .42, 2.95, t + .42, 3.65)), 0, .16)
    e.pediment("stucco", t - .72, t + .72, 3.92, .42, 0, .2, True)
    e.bump("stucco", t, 4.35, .2, .1, .18, 6)
    # The brown block to the south and west.
    e = m.front(SE, (SE[0], .75))
    x = lambda v: v - SE[1]
    door = s.box(x(-2.82), FRONT_DOOR, x(-1.88), FRONT_DOOR + 2.75)
    top = FRONT_DOOR + 2.1
    holes = [sash(e, x(-6.9), .53, 1.45, 3.3, 3, 4, reveal=STOCK), door]
    cut(e, STOCK, DEEP, BLOCK, holes)
    e.reveal("stucco", door, -.25)
    a, b = x(-2.82), x(-1.88)
    flat(e, "dark", a, b, FRONT_DOOR, top, -.25)
    for k in (0, 1):
        for y0, y1 in ((.2, .75), (.9, 1.5), (1.62, 1.95)):
            q = a + .12 + k * .4
            e.box("dark", q, q + .28, FRONT_DOOR + y0, FRONT_DOOR + y1, -.25, -.22, (4,))
    flat(e, "stucco", a, b, top, top + .08, -.2)
    flat(e, "glass", a, b, top + .08, FRONT_DOOR + 2.75, -.24)
    for q in (a - .26, b):
        e.box("stucco", q, q + .26, FRONT_DOOR, FRONT_DOOR + 2.75, 0, .1)
        e.box("stucco", q + .03, q + .23, FRONT_DOOR + 2.35, FRONT_DOOR + 2.85, .1, .38)
    e.box("stucco", a - .3, b + .3, FRONT_DOOR + 2.75, FRONT_DOOR + 2.92, 0, .2)
    e.box("lead", a - .55, b + .55, FRONT_DOOR + 2.92, FRONT_DOOR + 3.08, 0, .55)
    for k in range(4):                                 # steps, and their rails
        e.box("stucco", a - .45, b + .45, DEEP, FRONT_DOOR * (1 - k / 4), .02 if k == 0 else .35 + .32 * k, .67 + .32 * k, (4,))
    for q in (a - .38, b + .38):
        for d, h in ((.12, FRONT_DOOR), (.75, FRONT_DOOR * .75), (1.45, FRONT_DOOR * .25)):
            e.box("dark", q - .03, q + .03, h, h + .95, d - .03, d + .03)
        p, r = e.at(q, FRONT_DOOR + .92, .1), e.at(q, FRONT_DOOR * .25 + .92, 1.45)
        m.beam("dark", p, r, .06, .06, [0, 1, 0])
    south = m.front(SW, SE)
    y = lambda u: u - SW[0]
    holes = [arched(south, y(u)) for u in (7.6, 3.2, -1.2, -5.6)] + [sash(south, y(-9.9), .55, 1.45, 3.4, 3, 4, reveal=STOCK)]
    cut(south, STOCK, DEEP, BLOCK, holes)
    west = m.front((SW[0], FRONT), SW)
    z = lambda v: FRONT - v
    holes = [sash(west, z(v), .6, 1.4, 3.35, 3, 4, reveal=STOCK) for v in (4.4, .8, -2.8, -6.4)]
    holes += [sash(west, z(v), .95, *BASEMENT, 6, 3, reveal=STOCK) for v in (4.4, .8, -2.8, -6.4)]
    holes += [sash(west, z(7.9), .55, 1.0, 2.85, 3, 4, reveal=STOCK), sash(west, z(7.9), .55, 3.65, 4.3, 3, 2, reveal=STOCK)]
    cut(west, STOCK, DEEP, BLOCK, holes)
    for h in holes:
        a, _, b, t = h.bounds
        west.relief(RED, s.Polygon([(a, t + .01), (b, t + .01), (b + .14, t + .27), (a - .14, t + .27)]), .012, .012, "none")
    north = m.front((SE[0], .75), (5.6, .75))
    cut(north, STOCK, DEEP, BLOCK)
    m.parapet(STOCK, block, BLOCK_ROOF, BLOCK, .3, "lead")
    ring = [(5.6, .75), (WEST, .75), (WEST, FRONT), (SW[0], FRONT), SW, SE, (SE[0], .75)]
    m.sweep("lead", [(SW[0], FRONT), SW, SE, (SE[0], .75), (5.6, .75)], [(0, BLOCK - .06), (.05, BLOCK - .06), (.05, BLOCK + .02), (-.3, BLOCK + .02)], False)
    m.band("stucco", [(SW[0], 6.4), SW, SE, (SE[0], .75), (6.6, .75)], *PLINTH, .05, False)
    # The low walls on the terrace, the porch with its tiled roof, and the scrolls.
    low_wall(m, True), low_wall(m, False)
    scroll(m, True), scroll(m, False)
    u1, v0 = PORCH
    ring = [(EAST, v0), (u1, v0), (u1, FRONT - .3)]
    P, Q = m.front(*ring[:2]), m.front(*ring[1:])
    door = s.box(.75, PORCH_DOOR, 1.7, PORCH_DOOR + 2.4)
    cut(P, RED, DEEP, CAP, [door]); cut(Q, RED, DEEP, CAP)
    flat(P, "dark", .75, 1.7, PORCH_DOOR, PORCH_DOOR + 2.4, -.25)
    P.reveal("stucco", door, -.25)
    P.surround("stucco", door, .13, 0, .05, False)
    for k in range(4):
        P.box("stucco", 0, 2.35, DEEP, PORCH_DOOR * (1 - k / 4), .02 if k == 0 else .3 + .32 * k, .62 + .32 * k, (4,))
    m.quoins("stucco", *ring, .65, BAND[0], .62, .42, .3)
    m.band("stucco", ring, *BAND, .08, False)
    m.band("stucco", ring, .5, .65, .08, False)
    m.sweep("stucco", ring, [(0, CAP - .25), (.06, CAP - .25), (.06, CAP - .1), (.16, CAP - .04), (.16, CAP + .04), (0, CAP + .08)], False)
    P.box("stucco", P.length - .55, P.length + .04, BAND[1], CAP - .25, 0, .04); Q.box("stucco", -.04, .55, BAND[1], CAP - .25, 0, .04)
    P.box("stucco", 0, .3, BAND[1], CAP - .25, 0, .04)
    flat(Q, "dark", 1.2, 1.95, .95, 2.0, .08)          # a notice board, left blank
    y, apex = CAP + .05, (EAST, 8.95, 7.85)
    m.face(STOCK, (EAST, v0 - .12, y), (u1 + .12, v0 - .12, y), apex)
    m.face(STOCK, (u1 + .12, v0 - .12, y), (u1 + .12, 8.95, y), apex)
    m.deck("lead", s.box(EAST, FRONT - .55, u1, FRONT), CAP)
    d = m.front((7.25, v0 + .05), (8.45, v0 + .05))    # the dormer
    hole = sash(d, .6, .42, 5.12, 5.72, 3, 2, -.05, reveal=None, sill=False)
    cut(d, "stucco", 5.0, 5.8, [hole])
    for a, b in (((8.45, v0 + .05), (8.45, v0 + 1.4)), ((7.25, v0 + 1.4), (7.25, v0 + .05))):
        cut(m.front(a, b), STOCK, 5.0, 5.8)
    r = (7.85, v0 + .75, 6.35)
    back = [(7.85, v0 + 1.95, 6.35), (8.6, v0 + 1.2, 5.78), (7.1, v0 + 1.2, 5.78)]
    m.face(STOCK, (7.1, v0 - .1, 5.78), (8.6, v0 - .1, 5.78), r)
    m.face(STOCK, (8.6, v0 - .1, 5.78), back[1], back[0], r)
    m.face(STOCK, back[2], (7.1, v0 - .1, 5.78), r, back[0])
    # The yard side of the wall with the gate to the terrace.
    g = m.front((u1, FRONT - .4), (12.15, FRONT - .4))
    gate = s.box(10.45 - u1, TERRACE, 11.6 - u1, 3.2)
    cut(g, RED, DEEP, CAP, [gate])
    m.deck("lead", s.box(u1, FRONT - .4, 12.15, FRONT), CAP + .01)
    g.box("lead", 0, 2.0, CAP - .06, CAP + .02, 0, .05, (4,))
    # The summerhouses and the terrace wall between them.
    for (box, foot), side in zip(SUMMER, (False, True)):
        summerhouse(m, box, foot, side)
    m.block(STOCK, -9.2, 13.05, 12.15, 13.5, DEEP, TERRACE_WALL)
    m.block(STOCK, -9.3, FRONT - .4, 12.25, 13.1, DEEP, TERRACE)
    m.block(STOCK, -9.2, 12.98, 12.15, 13.57, TERRACE_WALL, TERRACE_WALL + .1, bottom=True)
    # The railings between the steps, where OSM has a fence.
    for line in ([(10.8, -3.35), (12.5, -3.35), (12.5, -8.4), (11.9, -10.1)], [(7.5, 2.65), (10.85, 2.6), (12.3, 1.6), (12.55, 1.0), (12.55, -1.35), (10.8, -1.35)]):
        for a, b in zip(line, line[1:]):
            w = m.front(a, b)
            w.box(STOCK, 0, w.length, DEEP, RAILING + .12, -.14, .14)
            for y in (.3, 1.15):
                w.box("dark", 0, w.length, RAILING + y, RAILING + y + .05, -.05, .05, (4,))
            k = max(1, round(w.length / .32))
            for q in range(k + 1):
                x = np.clip(q * w.length / k, .05, w.length - .05)
                w.box("dark", x - .03, x + .03, RAILING + .12, RAILING + 1.32, -.05, .05, (0, 1))
    return m


def far():
    m = Site(FAR, POINT, ORIGIN, ANGLE)
    solid = lambda name, ring, y0, y1, top=None: m.extrude(name, s.Polygon(ring), y0, y1, top, True)
    solid(RED, OCTAGON, -4, ROOF - .7)
    solid("stucco", s.Polygon(OCTAGON).buffer(.42, join_style="mitre").exterior.coords, ROOF - .5, ROOF, "lead")
    solid("stucco", s.Polygon(OCTAGON).buffer(.05, join_style="mitre").exterior.coords, ROOF - .72, ROOF - .5)
    rim = s.Polygon(OCTAGON)
    rim = rim.difference(rim.buffer(-.5, join_style="mitre")).difference(s.union_all([s.box(*b).buffer(.02, join_style="mitre") for b in TURRETS]))
    m.extrude("stucco", rim, ROOF, RAIL)
    walls = m.sides(OCTAGON)
    for i, w in enumerate(walls):
        c = 1.98 if i == 3 else w.length - 1.98 if i == 5 else w.length / 2
        for q, half, y0, y1, f in ([(c - 2.9, .5, 4.95, 9.3, .3), (c, .88, 4.3, 9.3, .4), (c + 2.9, .5, 4.95, 9.3, .3)] if i == 4 else [(c, .78, 4.87, 8.97, .42)]):
            flat(w, "stucco", q - half - f, q + half + f, y0 - .2, y1 + f, .03); flat(w, "pane", q - half, q + half, y0, y1, .06)
        for a, b in ((0, .56), (w.length - .56, w.length)):
            flat(w, "stucco", a, b, BAND[1], BRICK, .04)
        flat(w, "stucco", 0, w.length, *BAND, .06)
    n = walls[4]
    n.box("stucco", n.length / 2 - 1.6, n.length / 2 + 1.6, 3.8, 4.95, 0, .74)
    for q in (-2.9, 0, 2.9):
        flat(n, "stucco", n.length / 2 + q - .7, n.length / 2 + q + .7, .8, 3.45, .03); flat(n, "pane", n.length / 2 + q - .5, n.length / 2 + q + .5, .95, 3.25, .06)
    for i, box in enumerate(TURRETS):
        ring = box_ring(*box)
        solid("stucco", ring, ROOF, 13.5)
        solid("stucco", s.box(*box).buffer(.33, join_style="mitre").exterior.coords, 13.5, 13.8, "lead")
        S, E, N, W = m.sides(ring)
        for w in (N, W if i else E):
            flat(w, STOCK, .52, w.length - .52, ROOF, 13.4, .03); flat(w, "pane", w.length / 2 - .3, w.length / 2 + .3, 12.1, 13.1, .06)
        cu, cv = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        m.bell("lead", cu, cv, [SMALL[0], *SMALL[1::2]], 13.8)
        m.face("lead", *[(cu + a * .16, cv + b * .16, 15.02) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        if i:
            m.block("lead", cu - .25, cv - .25, cu + .25, cv + .25, 15.0, 15.5)
            m.ball("lead", cu, cv, 15.65, .3, 6, 4)
        else:
            m.ball("ball", cu, cv, 16.0, .78, 10, 6)
            m.block("dark", cu - .25, cv - .25, cu + .25, cv + .25, 14.9, 19.4, bottom=True)
            m.block("dark", cu - 1.3, cv - .25, cu + 1.3, cv + .25, 19.3, 19.6, bottom=True)
            m.block("dark", cu - .25, cv - 1.3, cu + .25, cv + 1.3, 19.3, 19.6, bottom=True)
    solid(STOCK, [SE, (SE[0], .75), (WEST + CUT, .75), (WEST, 2.5), (WEST, FRONT), (SW[0], FRONT), SW], DEEP, BLOCK, "lead")
    e, south, west = m.front(SE, (SE[0], .75)), m.front(SW, SE), m.front((SW[0], FRONT), SW)
    for w, a, b in ((e, 0, e.length), (south, 0, south.length), (west, 3.1, west.length)):
        flat(w, "stucco", a, b, *PLINTH, .04)
    flat(e, "pane", 1.77, 2.83, 1.45, 3.3, .04); flat(e, "stucco", 6.14, 7.59, .7, 3.7, .04); flat(e, "dark", 6.38, 7.32, .7, 2.8, .07)
    for u in (7.6, 3.2, -1.2, -5.6):
        flat(south, "pane", u - SW[0] - 1.25, u - SW[0] + 1.25, 1.25, 3.7, .04)
    for v in (4.4, .8, -2.8, -6.4):
        flat(west, "pane", FRONT - v - .6, FRONT - v + .6, 1.4, 3.35, .04)
    u1, v0 = PORCH
    solid(RED, box_ring(EAST - .5, v0, u1, FRONT), DEEP, CAP, "lead")
    solid(RED, box_ring(-9.2, FRONT - .5, WEST + .1, FRONT + .02), DEEP, CAP, "lead")
    r = [(EAST, v0, CAP), (u1, v0, CAP), (u1, 8.95, CAP), (EAST, 8.95, CAP)]
    apex = (EAST, 8.95, 7.85)
    for a, b in zip(r, [*r[1:], r[0]]):
        if a[0] != EAST or b[0] != EAST:
            m.face(STOCK, a, b, apex) if a[1] != b[1] or a[1] == v0 else m.face("stucco", a, b, apex)
    for x, k in ((EAST, 1), (WEST, -1)):
        pts = [(x + k * d, h) for d, h in ((0, CAP), (2.95, CAP), (2.95, 5.62), (2.6, 6.1), (1.72, 6.55), (1.1, 7.15), (.65, 8.1), (.55, 9.05), (0, 9.05))]
        w = m.front((x + 5, FRONT + .03), (x - 5, FRONT + .03))
        shape = s.Polygon([(x + 5 - u, h) for u, h in pts])
        w.relief("stucco", shape, -.6, 0)
        core = s.Polygon([(x + 5 - u, h) for u, h in ((x, CAP + .02), (x + k * 1.9, CAP + .02), (x + k * 1.9, 5.9), (x + k * .9, 6.6), (x + k * .4, 7.6), (x, 8.2))])
        w.relief(RED, core, .03, .03, "none")
        w = m.front((x - 5, FRONT - .57), (x + 5, FRONT - .57))
        w.relief("stucco", s.Polygon([(u - x + 5, h) for u, h in pts]), 0, 0, "none")
        a, b = sorted((x, 12.15 if k > 0 else -9.2))
        w = m.front((b, FRONT + .02), (a, FRONT + .02))
        flat(w, "stucco", 0, w.length, *BAND, .05); flat(w, "stucco", 0, w.length, CAP - .12, CAP, .05)
        c = b - (7.95 if k > 0 else -5.4)
        flat(w, "stucco", c - .72, c + .72, .8, 3.42, .03); flat(w, "pane", c - .52, c + .52, .95, 3.22, .06)
    for a, b in ((u1, 10.45), (11.6, 12.25)):          # the wall beside the gate to the terrace, and over it
        m.block(RED, a, FRONT - .55, b, FRONT, DEEP, CAP, bottom=True)
    m.block(RED, 10.4, FRONT - .55, 11.65, FRONT, 3.2, CAP, "lead", True)
    for box, y in SUMMER:
        ring = box_ring(*box)
        solid(STOCK, ring, DEEP, y)
        solid(BRIGHT, ring, y, y + 5.0)
        solid("stucco", s.box(*box).buffer(.24, join_style="mitre").exterior.coords, y + 5.0, y + 5.24, "lead")
        for w in m.sides(ring):
            for a, b in ((0, .54), (w.length - .54, w.length)):
                flat(w, "stucco", a, b, y, y + 4.95, .04)
            flat(w, "stucco", .54, w.length - .54, y + 2.88, y + 3.18, .05)
            flat(w, "pane", w.length / 2 - .48, w.length / 2 + .48, y + .92, y + 2.5, .04)
            flat(w, "pane", w.length / 2 - .48, w.length / 2 + .48, y + 3.68, y + 4.34, .04)
        cu, cv = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        m.bell("lead", cu, cv, [DOME[0], *DOME[1:-1:2], DOME[-1]], y + 5.22)
        m.block("lead", cu - .27, cv - .27, cu + .27, cv + .27, y + 7.55, y + 8.7)
        m.ball("lead", cu, cv, y + 8.87, .3, 6, 4)
    m.block(STOCK, -9.3, 13.0, 12.25, 13.55, DEEP, TERRACE_WALL + .1, "lead", True)
    m.block(STOCK, -9.3, FRONT - .5, 12.25, 13.1, DEEP, TERRACE, bottom=True)
    return m


if __name__ == "__main__":
    here = Path(__file__).with_suffix("")
    build().save(f"{here}.glb")
    far().save(f"{here}-far.glb")
