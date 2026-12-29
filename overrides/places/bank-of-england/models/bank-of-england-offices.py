"""The Bank of England, the high building of Herbert Baker in the middle: four wings round the courts, the front with its
twelve columns and pediment, the round bay to the west and the two wings with columns to the north.
bank-of-england.py has the outer wall and the domes.

OSM relation/553472 v43 with its parts, EA 1 m LiDAR and the photos in models.geojson."""

from pathlib import Path

import numpy as np
import shapely as s

from bank import (ATTIC, AXIS, BAND, DEPTH, LEDGE, RIDGE, TOP_RAIL, WALL_TOP, Face, arch, at, balustrade, band, block, column, courses, figure,
                  flat, frame, glazed, model, offset, path, post, quad, solid, strips, turned, turned_by, urn)

HERE = Path(__file__).resolve().parent
NAMES = "stone", "stone:dark", "leaded", "lead", "tiles", "metal"
WEST_X, EAST_X, SOUTH_Y = -34.3, 48.78, -34.87          # the long walls, in the turned axes
SIDE = 12.4                                             # from the axis to the sides of the front block

# The corners of the building, against the clock. The south, east and west walls lie in the turned axes.
CURVE_EAST = [(40.4, 30.2), (38.4, 30.6), (35.4, 31.4), (33.0, 32.7), (30.9, 34.8), (29.6, 36.8), (28.6, 38.6)]
WING_EAST = [(6.15, 39.5), (6.64, 51.8), (-3.52, 52.2), (-4.03, 39.75)]
WING_WEST = [(-26.91, 40.7), (-26.35, 53.0), (-36.37, 53.32), (-36.66, 46.97)]
CURVE_WEST = [(-36.75, 44.4), (-37.1, 43.0), (-37.9, 41.85), (-39.0, 41.1), (-40.4, 40.8)]
CORNER = [(-52.26, 41.0), (-55.7, 35.77)]
OUTLINE = np.array([turned_by(WEST_X, SOUTH_Y), turned_by(EAST_X, SOUTH_Y), *CURVE_EAST, *WING_EAST, *WING_WEST, *CURVE_WEST, *CORNER])
GREAT_COURT = s.Polygon([turned_by(*p) for p in ((-19.6, -21.5), (34.1, -21.5), (34.1, 5.4), (29.35, 5.4), (29.35, .9), (-14.7, .9), (-14.7, 5.7), (-19.6, 5.7))])
OVAL_COURT = s.Polygon([(-32.4, 19.5), (-31.4, 16.2), (-29.2, 13.8), (-26.4, 12.6), (-20.7, 13.5), (-13.5, 17.05), (-15.2, 22.2), (-16.04, 28.4), (-24.4, 28.4), (-29.2, 27.2), (-31.9, 24)])

LOWER, UPPER = (30.95, 33.95), (35.6, 37.7)             # the two rows of windows
SMALL = (31.2, 32.95), (35.5, 36.95)                    # the square windows of the curved walls
SHOWN = 22.0                                            # what is below stands behind the outer wall


def window(f, holes, c, rows=("arch", "lower", "upper"), half=.66):
    """One column of windows of the plain walls."""
    if "arch" in rows:
        q = arch(c, .92, 26.3, 28.75, 5)
        holes.append(q)
        glazed(f, "stone", q, .4, 0, 2, 1)
    if "lower" in rows:
        q = s.box(c - half, LOWER[0], c + half, LOWER[1])
        holes.append(q)
        glazed(f, "stone", q, .3, 0, 2, 4)
        frame(f, "stone", q, .2, sides="none")
        f.box("stone", c - half - .42, c + half + .42, LOWER[1] + .38, LOWER[1] + .62, 0, .36, (4,))
    if "upper" in rows:
        q = s.box(c - half, UPPER[0], c + half, UPPER[1])
        holes.append(q)
        glazed(f, "stone", q, .3, 0, 2, 3)
        f.box("stone", c - half - .2, c + half + .2, UPPER[0] - .2, UPPER[0], 0, .16, (4,))


def venetian(f, holes, c, oval=True):
    """The large window with a round head between two narrow ones, on a small balcony."""
    mid = arch(c, .78, 31.1, 34.95, 7)
    sides = [s.box(c + q * 1.42 - .27, 31.1, c + q * 1.42 + .27, 33.55) for q in (-1, 1)]
    for q in (mid, *sides):
        holes.append(q)
        glazed(f, "stone", q, .4, 0, 3 if q is mid else 1, 4)
    for x in (-1.98, -.97, .97, 1.98):
        post(f.m, "stone", f.spot(c + x, .2), 31.0, 33.6, .14)
    for q in (-1, 1):
        f.box("stone", c + q * 1.48 - .72, c + q * 1.48 + .72, 33.6, 33.98, 0, .42, (4,))
    f.relief("stone", arch(c, 1.3, 33.6, 35.45, 5).difference(arch(c, .9, 33, 35.05, 5)), 0, .3)
    f.box("stone", c - 1.55, c + 1.55, BAND - .25, BAND, 0, .8)
    balustrade(f, "stone", c - 1.5, c + 1.5, BAND, 31.6, .6, 3.2, .35, .2, .4, simple=True)
    if oval:
        t = np.arange(10) * np.pi / 5
        q = s.Polygon(np.stack([c + .58 * np.cos(t), 36.75 + .85 * np.sin(t)], 1))
        holes.append(q)
        glazed(f, "stone", q, .3, 0, 2, 3)
        frame(f, "stone", q, .24, sill=False, sides="none")


def quoins(f, c, z0, z1, way=1, high=.62, out=.07):
    """The larger stones at a corner. way is the side to which they run."""
    n = int((z1 - z0) / high)
    for k in range(0, n, 2):
        a, b = sorted((c, c + way * (.95 if k % 4 else .65)))
        f.box("stone", a, b, z0 + k * high + .04, z0 + (k + 1) * high - .04, 0, out, (3 if way > 0 else 5, 4))


def dormer(f, c, wide=False):
    """A window in the roof, with a flat or a curved head."""
    half, d0, d1 = (1.55 if wide else .82), -4.2, -1.55
    f.box("stone", c - half - .22, c + half + .22, ATTIC + .2, 44.75, d0, d1, (0, 4))
    for k in range(3 if wide else 2):
        w = 2 * half / (3 if wide else 2)
        f.box("leaded", c - half + k * w + .07, c - half + (k + 1) * w - .07, ATTIC + .5, 44.6, d1, d1 + .05, (0, 1, 3, 4, 5))
    f.box("stone", c - half - .4, c + half + .4, 44.75, 44.95, d0, d1 + .3, (4,))
    if wide:
        f.pediment("stone", c - half - .4, c + half + .4, 45.0, .5, -2.4, d1 + .3, arc=True)
    f.floor("tiles", c - half - .4, c + half + .4, d0, d1 + .25, 44.97)


def aedicule(f, c):
    """A small temple front that breaks the balustrade below a wide window of the roof."""
    for q in (-1, 1):
        for e in (1.42, .98):
            post(f.m, "stone", f.spot(c + q * e, -.35), LEDGE, 41.9, .17)
        f.box("stone", c + q * 1.2 - .5, c + q * 1.2 + .5, LEDGE, 41.9, -1.5, -.75, (0, 1, 4))
        urn(f.m, "stone", *f.spot(c + q * 2.2, -.3), TOP_RAIL, 1.25, True)
    f.box("leaded", c - .62, c + .62, LEDGE, 41.4, -1.5, -1.42, (0, 4))
    f.box("stone", c - 1.75, c + 1.75, 41.9, 42.25, -1.5, 0, (4,))
    f.pediment("stone", c - 1.8, c + 1.8, 42.35, .75, -2.2, .08)
    for q in (-1, 1):
        quad(f.m, "lead", f.at(c, 43.1, .08), f.at(c + q * 1.8, 42.35, .08), f.at(c + q * 1.8, 42.35, -2.2), f.at(c, 43.1, -2.2), [*(f.step * q), 3])


def side(m, a, b, axes, big=(), ends=(1, 1), bay=3.45, rows=("arch", "lower", "upper"), rail=True, top=True, rail_from=None):
    """One plain side. axes has the middles of the windows, and big those of the Venetian ones."""
    f = Face(m, a, b)
    holes = []
    for c in axes:
        window(f, holes, c, rows)
    for c in big:
        venetian(f, holes, c)
        if "arch" in rows:
            window(f, holes, c, ("arch",))
    f.plate("stone", s.box(0, SHOWN, f.size, WALL_TOP).difference(s.union_all(holes)))
    f.plate("stone", s.box(0, DEPTH, f.size, SHOWN))
    if ends[0]:
        quoins(f, 0, BAND, WALL_TOP, 1)
    if ends[1]:
        quoins(f, f.size, BAND, WALL_TOP, -1)
    if rail:
        cuts = [(c - 2.5, c + 2.5) for c in big] if top else []
        p = rail_from or 0
        for x, y in [*cuts, (f.size, f.size)]:
            balustrade(f, "stone", p, x, LEDGE, TOP_RAIL, -.12, bay, .8, .3, .85, simple=True)
            p = y
    if top:
        for c in axes:                      # the windows of the attic and of the roof
            f.box("leaded", c - .55, c + .55, 40.3, 41.75, -1.5, -1.45, (0, 1, 3, 4, 5))
            dormer(f, c)
        for c in big:
            aedicule(f, c)
            dormer(f, c, True)
    return f


def dentils(f, a=0, b=None, z=38.45, pitch=1.5):
    b = b or f.size
    n = round((b - a) / pitch)
    for k in range(n):
        c = a + (k + .5) * (b - a) / n
        f.box("stone", c - .18, c + .18, z, z + .27, .1, .52, (1, 4))


CORNICE = [(0, WALL_TOP), (.1, WALL_TOP + .1), (.1, 38.72), (.62, 38.78), (.68, LEDGE), (-1.5, LEDGE + .02)]


def roofs(m, far=False):
    """The attic behind the balustrade, the tiled slopes and the flat top with its machine rooms."""
    line = OUTLINE if not far else np.asarray(s.Polygon(OUTLINE).simplify(.7).exterior.coords)[:-1]
    if s.Polygon(line).exterior.is_ccw is False:
        line = line[::-1]
    band(m, "stone", line, [(-1.5, LEDGE), (-1.5, ATTIC - .3), (-1.3, ATTIC - .2), (-1.3, ATTIC)], True)
    band(m, "tiles", line, [(-1.25, ATTIC), (-4.75, RIDGE)], True)
    top = s.Polygon(offset(line, -4.75, True)).buffer(0)
    holes = []
    for court in (GREAT_COURT, OVAL_COURT):
        ring = path(court)[::-1]            # its outside looks into the court
        band(m, "stone", ring, [(0, DEPTH), (0, 42.0), (.25, 42.1), (.25, 42.4), (-.6, 42.5)], True)
        band(m, "tiles", ring, [(-.6, 42.5), (-3.9, RIDGE)], True)
        holes.append(s.Polygon(offset(ring, -3.9, True)).buffer(0))
        if not far:
            for a, b in zip(ring, np.roll(ring, -1, axis=0)):
                f = Face(m, a, b)
                n = int(f.size / 3.4)
                for k in range(n):
                    c = (k + .5) * f.size / n
                    for z in (22.4, 26.4, 30.4, 34.4, 38.2):
                        f.box("leaded", c - .65, c + .65, z, z + 2.1, 0, .1, (0, 1, 3, 4, 5))
    flat(m, "lead", top.difference(s.union_all(holes)), RIDGE)
    if not far:
        band(m, "lead", line, [(-4.55, RIDGE - .15), (-4.55, RIDGE + .12), (-4.95, RIDGE + .12), (-4.95, RIDGE)], True)
    # The two lower blocks in the great court, and the machine rooms on the roof.
    for x0, x1 in ((-14.7, -9.8), (24.05, 29.35)):
        solid(m, "stone", s.Polygon([turned_by(*p) for p in ((x0, -21.5), (x1, -21.5), (x1, .9), (x0, .9))]), DEPTH, 30.2, "lead")
    for x0, x1, z in ((-19.6, -14.7, 19.4), (29.35, 34.1, 21.8)):
        flat(m, "lead", s.Polygon([turned_by(*p) for p in ((x0, -21.5), (x1, -21.5), (x1, 5.6), (x0, 5.6))]), z)
    for ring, z in (([(-6, 28.5), (14, 28.5), (14, 32.5), (-6, 32.5)], 52.0), ([(-10.5, 17), (-2.5, 17), (-2.5, 28), (-10.5, 28)], 52.0),
                    ([(-23, 1.5), (-13, 4.5), (-4, 5), (-1.5, 11), (-3, 14.5), (-8, 17), (-14.5, 16), (-13, 10.5), (-20, 8)], 53.8),
                    ([(0, 18.5), (12, 18.5), (27, 23.5), (27.5, 28.4), (10, 28.4), (9, 22.5), (0, 21.5)], 53.6)):
        solid(m, "lead", s.Polygon(ring), RIDGE, z)


# The front on Threadneedle Street.
def front(m):
    A = lambda x, y: turned_by(AXIS + x, y)
    # The block behind, with a side to the west and one to the east.
    for q in (-1, 1):
        a, b = (A(-SIDE, SOUTH_Y), A(-SIDE, -47.2)) if q < 0 else (A(SIDE, -47.2), A(SIDE, SOUTH_Y))
        f = Face(m, a, b)
        c = 5.7 if q < 0 else f.size - 5.7
        holes = []
        venetian(f, holes, c, False)
        window(f, holes, c, ("arch",))
        for x, z0, z1, h in ((c, 36.0, 37.35, .55), (c - 3.1, 27.0, 28.3, .55), (c + 3.1, 27.0, 28.3, .55)):
            p = s.box(x - h, z0, x + h, z1)
            holes.append(p)
            glazed(f, "stone", p, .3)
        f.plate("stone", s.box(0, SHOWN, f.size, WALL_TOP).difference(s.union_all(holes)))
        f.plate("stone", s.box(0, DEPTH, f.size, SHOWN))
        for x in (c - 3.1, c + 3.1):
            f.garland("stone", x - .9, x + .9, 37.1, .5, 0, .13, 5)
        quoins(f, f.size if q < 0 else 0, BAND, WALL_TOP, q)
        balustrade(f, "stone", 0, f.size, LEDGE, TOP_RAIL, -.12, 4.0, .9, .3, .85, simple=True)
        dentils(f)
        g = Face(m, A(-SIDE, -47.2), A(-9.6, -47.2)) if q < 0 else Face(m, A(9.6, -47.2), A(SIDE, -47.2))
        g.plate("stone", s.box(0, DEPTH, g.size, WALL_TOP))
        quoins(g, 0 if q < 0 else g.size, BAND, WALL_TOP, -q)
        g.box("stone", 0, g.size, LEDGE, TOP_RAIL, -.4, .05, (0,))
        dentils(g)
        band(m, "stone", [A(-SIDE, SOUTH_Y), A(-SIDE, -47.2), A(-9.6, -47.2)] if q < 0 else [A(9.6, -47.2), A(SIDE, -47.2), A(SIDE, SOUTH_Y)],
             [(0, 29.65), (.14, 29.75), (.14, BAND - .3), (.3, BAND - .2), (.3, BAND), (0, BAND)])
        band(m, "stone", [A(-SIDE, SOUTH_Y), A(-SIDE, -47.2), A(-9.6, -47.2)] if q < 0 else [A(9.6, -47.2), A(SIDE, -47.2), A(SIDE, SOUTH_Y)], CORNICE)
    flat(m, "lead", s.Polygon([A(-SIDE, -47), A(SIDE, -47), A(SIDE, -34), A(-SIDE, -34)]), LEDGE + .1)
    # The lower part of the front, with the great arch and six figures.
    f = Face(m, A(-9.65, -50.45), A(9.65, -50.45))
    mid = f.size / 2
    portal = arch(mid, 1.3, 23.4, 28.75, 11)
    heads = [arch(mid + q * x, .6, 27.55, 29.0, 5) for q in (-1, 1) for x in (3.72, 6.98)]
    boxes = [s.box(mid + q * x - .6, 24.4, mid + q * x + .6, 26.05) for q in (-1, 1) for x in (3.72, 6.98)]
    stone = s.box(0, SHOWN, f.size, BAND - .7)
    wide = [portal.buffer(.55, join_style="mitre", mitre_limit=1.1), *[p.buffer(.3, join_style="mitre", mitre_limit=1.1) for p in heads + boxes]]
    joints = [z for z in np.arange(23.8, 29.5, .62)]
    slots = s.union_all([s.box(-1, z - .05, f.size + 1, z + .05) for z in joints]).difference(s.union_all(wide)).intersection(stone)
    f.plate("stone", stone.difference(s.union_all([portal, *heads, *boxes, slots])))
    f.plate("stone:dark", slots, -.05)
    for p in heads:
        glazed(f, "stone", p, .35, 0, 3, 2)
    for p in boxes:
        glazed(f, "stone", p, .35, 0, 3, 2)
        x0, _, x1, z = p.bounds
        f.box("stone", x0 - .25, x1 + .25, z + .1, z + .35, 0, .2, (4,))
    f.reveal("stone", portal, -2.6)
    f.plate("stone:dark", portal, -2.6)
    f.relief("stone", arch(mid, 1.0, 23.4, 27.3, 7).difference(arch(mid, .75, 23.4, 27.0, 7)), -2.6, -2.45)
    f.plate("leaded", arch(mid, .75, 23.4, 27.0, 7), -2.55)
    f.relief("stone", arch(mid, 1.75, 26.5, 29.2, 11).difference(arch(mid, 1.3, 26, 28.75, 11)), 0, .1)
    f.box("stone", mid - .5, mid + .5, 28.75, 29.75, 0, .4, (4,))
    f.bump("stone", mid, 29.25, .38, .4, .2, 6)
    for x in (2.04, 5.4, 8.68):
        for q in (-1, 1):
            c = mid + q * x
            f.box("stone", c - .5, c + .5, SHOWN, 26.0, 0, 1.0, (0, 4))
            f.box("stone", c - .6, c + .6, 26.0, 26.3, 0, 1.1, (4,))
            person = f.spot(c, .5)
            figure(m, *person, 26.3, 3.25, f.way)
            f.box("stone", c - .3, c + .3, 28.2, 29.4, 0, .4, (0, 4))
    for p, q in ((A(-9.65, -47.2), A(-9.65, -50.45)), (A(9.65, -50.45), A(9.65, -47.2))):
        g = Face(m, p, q)
        courses(g, "stone", 0, g.size, 23.5, BAND - .7, 0, .62, .05)
        g.plate("stone", s.box(0, SHOWN, g.size, 23.5))
    u = [A(-9.65, -47.2), A(-9.65, -50.45), A(9.65, -50.45), A(9.65, -47.2)]
    band(m, "stone", u, [(0, 29.75), (.1, 29.8), (.1, 30.0), (.35, 30.1), (.35, 30.3), (-.6, 30.3)])
    flat(m, "stone", s.Polygon([A(-9.65, -46.6), A(9.65, -46.6), A(9.65, -50.45), A(-9.65, -50.45)]), 30.3)
    # The gallery: six pairs of columns.
    xs = [q * x for x in (9.28, 8.32, 5.88, 4.87, 2.52, 1.56) for q in (-1, 1)]
    for a, b in ((-9.65, -7.95), (-6.25, -4.5), (-2.9, -1.2), (1.2, 2.9), (4.5, 6.25), (7.95, 9.65)):
        f.box("stone", mid + a, mid + b, 30.3, 31.1, -1.0, -.05, (0,))
    for a, b in ((-7.95, -6.25), (-4.5, -2.9), (-1.2, 1.2), (2.9, 4.5), (6.25, 7.95)):
        balustrade(f, "stone", mid + a, mid + b, 30.3, 31.1, -.4, 9, .01, .25, .36, simple=True)
    for x in xs:
        column(m, "stone", f.spot(mid + x, -.55), f.way, 31.1, 37.55, .33, sides=10, simple=True)
    back = Face(m, A(-9.6, -46.6), A(9.6, -46.6))
    c = back.size / 2
    moon = arch(c, .98, 31.0, 34.75, 9)
    panes = [s.box(c + x - .62, 36.05, c + x + .62, 37.35) for x in (-7.3, -4.05, 0, 4.05, 7.3)]
    doors = [s.box(c + x - .62, 30.9, c + x + .62, 33.7) for x in (-7.3, -4.05, 4.05, 7.3)]
    back.plate("stone", s.box(0, 30.3, back.size, 38.0).difference(s.union_all([moon, *panes, *doors])))
    glazed(back, "stone", moon, .3, 0, 5, 4)
    frame(back, "stone", moon, .3, sill=False)
    for p in panes:
        glazed(back, "stone", p, .3, 0, 3, 2)
    for p in doors:
        glazed(back, "stone", p, .3, 0, 2, 4)
        frame(back, "stone", p, .18, sill=False)
        x0, _, x1, z = p.bounds
        back.box("stone", x0 - .4, x1 + .4, z + .35, z + .6, 0, .35, (4,))
    back.garland("stone", c - .9, c + .9, 35.75, .45, 0, .17, 7)
    for p, q in ((A(-9.6, -47.2), A(-9.6, -46.6)), (A(9.6, -46.6), A(9.6, -47.2))):
        Face(m, q, p).plate("stone", s.box(0, 30.3, .6, 38.0))
    flat(m, "stone", s.Polygon([A(-9.9, -46.6), A(9.9, -46.6), A(9.9, -50.4), A(-9.9, -50.4)]), 37.55, False)
    for k in range(5):                      # deep panels in the ceiling
        x = (-7.3, -4.05, 0, 4.05, 7.3)[k]
        flat(m, "stone:dark", s.Polygon([A(x - 1, -47.1), A(x + 1, -47.1), A(x + 1, -49.2), A(x - 1, -49.2)]), 37.53, False)
    u = [A(-9.75, -47.0), A(-9.75, -50.45), A(9.75, -50.45), A(9.75, -47.0)]
    band(m, "stone", u, [(0, 37.55), (0, 37.85), (.05, 37.9), (.05, 38.25), (.16, 38.3), (.16, 38.55), (.62, 38.62), (.66, 38.9), (-.1, 38.9)])
    g = Face(m, u[1], u[2])
    dentils(g, z=38.3, pitch=.6)
    # The pediment and the low roof behind it.
    c = g.size / 2
    half, foot, peak = c + .66, 38.9, 42.55
    g.plate("stone", s.Polygon([(c - half, foot), (c + half, foot), (c, peak - .2)]), 0)
    edge = s.Polygon([(c - half, foot), (c, peak - .42), (c + half, foot), (c + half, foot + .3), (c, peak), (c - half, foot + .3)])
    g.relief("stone", edge, 0, .7)
    roof = [(c - half, foot + .3), (c, peak), (c + half, foot + .3)]
    for (x0, z0), (x1, z1) in zip(roof, roof[1:]):
        quad(m, "lead", g.at(x0, z0, .7), g.at(x1, z1, .7), g.at(x1, z1, -1.6), g.at(x0, z0, -1.6), [0, 0, 1])
    for q in (-1, 1):
        g.relief("stone", s.Point(c + q * 3.75, 39.95).buffer(.62, quad_segs=3).difference(s.Point(c + q * 3.75, 39.95).buffer(.4, quad_segs=3)), 0, .2)
        g.bump("stone", c + q * 3.75, 39.95, .3, 0, .15, 6)
    for x, z, r, out in ((0, 41.72, .28, .5), (0, 41.05, .5, .5), (-.55, 40.95, .3, .4), (-.35, 40.3, .55, .5), (.45, 39.8, .7, .5), (-.75, 39.5, .5, .4), (1.1, 39.4, .45, .4),
                         (.85, 41.1, .45, .25), (1.1, 40.6, .45, .25)):
        g.bump("stone", c + x, z, r, 0, out, 7)
    h = 9.6
    for q in (-1, 1):
        w = [A(q * h, -48.9), A(q * h, -33.5)]
        fw = Face(m, *(w if q > 0 else w[::-1]))
        fw.plate("stone", s.box(0, LEDGE, fw.size, 40.75))
        quad(m, "lead", at(*A(q * h, -48.9), 40.75), at(*A(q * h, -33.5), 40.75), at(*A(0, -33.5), 42.2), at(*A(0, -48.9), 42.2), [0, 0, 1])
    end = Face(m, A(-h, -48.9), A(h, -48.9))
    end.plate("stone", s.Polygon([(0, LEDGE), (2 * h, LEDGE), (2 * h, 40.75), (h, 42.2), (0, 40.75)]))
    pole = A(0, -47.6)                      # the flagpole, without a flag
    turned(m, "stone", *pole, [(.35, 41.8), (.35, 42.6), (.14, 42.7), (.08, 54.9), (.2, 55.0), (.2, 55.3), (0, 55.4)], 8)


def round_bay(m):
    """The bay on Princes Street, with a half round gallery of six columns."""
    A = turned_by
    x0, y0, y1 = -39.55, -6.3, 14.7
    mid, r = np.array(A(-39.75, 4.4)), 5.25
    # The square part.
    faces = [((WEST_X, y1), (x0, y1)), ((x0, y1), (x0, 4.4 + r)), ((x0, 4.4 - r), (x0, y0)), ((x0, y0), (WEST_X, y0))]
    for k, (a, b) in enumerate(faces):
        f = Face(m, A(*a), A(*b))
        c = f.size / 2
        holes = [arch(c, .92, 26.3, 28.75, 5), arch(c, .7, 31.0, 34.2, 5), arch(c, .62, 35.6, 37.4, 5)]
        for p in holes:
            glazed(f, "stone", p, .3, 0, 3, 3)
        for p in holes[1:]:
            frame(f, "stone", p, .24)
        f.plate("stone", s.box(0, SHOWN, f.size, WALL_TOP).difference(s.union_all(holes)))
        f.plate("stone", s.box(0, DEPTH, f.size, SHOWN))
        dentils(f)
        balustrade(f, "stone", 0, f.size, LEDGE, TOP_RAIL, -.12, 5, 1.1, .3, .85, simple=True)
        if k in (0, 2):
            quoins(f, f.size, SHOWN + 2, WALL_TOP, -1)
        else:
            quoins(f, 0, SHOWN + 2, WALL_TOP, 1)
    lines = [[A(WEST_X, y1), A(x0, y1), A(x0, 4.4 + r)], [A(x0, 4.4 - r), A(x0, y0), A(WEST_X, y0)]]
    for line in lines:
        band(m, "stone", line, [(0, 29.65), (.14, 29.75), (.14, BAND - .3), (.3, BAND - .2), (.3, BAND), (0, BAND)])
        band(m, "stone", line, CORNICE)
    # The half round part. t runs along the outside, from the north to the south.
    axis = np.arctan2(*(np.array(A(-1, 0)))[::-1])
    turn = lambda q: axis - np.pi / 2 + np.pi * q
    spot = lambda q, d: mid + (r + d) * np.array([np.cos(turn(q)), np.sin(turn(q))])
    arc = [spot(q, 0) for q in np.linspace(0, 1, 17)]
    band(m, "stone", arc, [(.25, DEPTH), (.25, 25.2), (.1, 25.5), (0, 25.6), *[(d, z + e) for z in np.arange(26.2, 29.6, .62) for d, e in ((0, -.05), (-.05, 0), (0, .05))],
                           (0, 29.7), (.12, 29.8), (.12, 30.3), (.32, 30.4), (.32, BAND), (-1.6, BAND)])
    for q in (1 / 6, 1 / 2, 5 / 6):         # round-headed windows
        w = spot(q, 0) - mid
        n = np.array([-w[1], w[0]]) / r
        f = Face(m, spot(q, -.12) - n * 1.5, spot(q, -.12) + n * 1.5)
        p = arch(1.5, .85, 26.0, 28.9, 7)
        f.relief("stone", arch(1.5, 1.12, 26.0, 29.25, 7).difference(p), 0, .22)
        f.plate("leaded", p, .13)
        for x in (1.2, 1.8):
            f.plate("stone", s.box(x - .04, 26, x + .04, 28.7).intersection(p), .17)
    inner = [spot(q, -2.0) for q in np.linspace(.04, .96, 11)]
    band(m, "stone", inner, [(0, BAND), (0, 37.9)])
    for q in (.27, .5, .73):
        w = (spot(q, 0) - mid) / r
        n = np.array([-w[1], w[0]])
        for z0, z1 in ((31.0, 33.9), (35.7, 37.2)):
            block(m, "leaded", spot(q, -2.0), w, 1.25, .2, z0, z1, (0, 1, 2))
        block(m, "stone", spot(q, -1.95), w, 2.1, .5, 34.2, 34.45, (2,))
    flat(m, "stone", s.Polygon([*[spot(q, -.05) for q in np.linspace(0, 1, 17)], *inner[::-1]]), 37.9, False)
    for q in (.085, .915):                  # the solid ends of the gallery
        w = (spot(q, 0) - mid) / r
        block(m, "stone", spot(q, -.95), w, 1.7, 1.9, BAND, 37.9, (0, 1))
    qs = np.linspace(.2, .8, 6)
    for q in qs:
        w = (spot(q, 0) - mid) / r
        block(m, "stone", spot(q, -.45), w, 1.0, .8, BAND, 31.5)
        column(m, "stone", spot(q, -.45), w, 31.5, 37.9, .33, sides=8, simple=True)
    for a, b in zip(qs, qs[1:]):
        f = Face(m, spot(a + .025, -.4), spot(b - .025, -.4))
        balustrade(f, "stone", 0, f.size, BAND, 31.5, 0, 9, .01, .25, .36, simple=True)
    band(m, "stone", arc, [(-.1, 37.9), (0, 37.9), (0, 38.2), (.1, 38.25), (.1, 38.72), (.62, 38.78), (.68, LEDGE), (-.5, LEDGE)])
    for a, b in zip(arc[::2], arc[2::2]):
        f = Face(m, a, b)
        dentils(f)
        balustrade(f, "stone", 0, f.size, LEDGE, TOP_RAIL, -.12, 9, .62, .3, .85, simple=True)
    flat(m, "lead", s.union_all([s.Polygon([A(WEST_X + .5, y0), A(WEST_X + .5, y1), A(x0, y1), A(x0, y0)]), s.Polygon([spot(q, 0) for q in np.linspace(0, 1, 17)]).buffer(.02)]), LEDGE + .06)


def north_wing(m, ring):
    """A wing that ends in a gallery of six columns above two figures. ring has its four corners against the clock."""
    p0, a, b, p1 = (np.array(q) for q in ring)
    f = Face(m, a, b)
    mid, w = f.size / 2, f.size
    hole = arch(mid, 1.0, 25.0, 29.2, 7)
    f.plate("stone", s.box(0, SHOWN, w, 29.9).difference(hole))
    f.plate("stone", s.box(0, DEPTH, w, SHOWN))
    glazed(f, "stone", hole, .5, 0, 3, 5)
    f.relief("stone", arch(mid, 1.35, 25.0, 29.55, 7).difference(hole), 0, .1)
    for z in np.arange(24.5, 29.6, .62):    # joints
        for x0, x1 in ((0, mid - 1.4), (mid + 1.4, w)):
            f.box("stone:dark", x0, x1, z - .04, z + .04, 0, .03, (0, 1, 3, 4, 5))
    for q in (-1, 1):
        c = mid + q * 3.3
        f.box("stone", c - .5, c + .5, SHOWN, 26.0, 0, 1.0, (0, 4))
        f.box("stone", c - .6, c + .6, 26.0, 26.3, 0, 1.1, (4,))
        figure(m, *f.spot(c, .5), 26.3, 3.2, f.way)
    # The gallery.
    deep = 2.3
    f.floor("stone", 0, w, -deep, 0, BAND)
    f.floor("stone:dark", 0, w, -deep, 0, 37.9, False)
    g = Face(m, f.spot(0, -deep), f.spot(w, -deep))
    panes = [s.box(mid + x - .6, z0, mid + x + .6, z1) for x in (-2.6, 0, 2.6) for z0, z1 in ((31.0, 33.9), (35.8, 37.2))]
    g.plate("stone", s.box(0, BAND, w, 37.9).difference(s.union_all(panes)))
    for p in panes:
        glazed(g, "stone", p, .3)
    xs = (.45, 1.4, 3.65, w - 3.65, w - 1.4, w - .45)
    for x0, x1 in ((0, 1.9), (3.15, 4.15), (w - 4.15, w - 3.15), (w - 1.9, w)):
        f.box("stone", x0, x1, BAND, 31.5, -.95, 0, (0,))
    for x0, x1 in ((1.9, 3.15), (4.15, w - 4.15), (w - 3.15, w - 1.9)):
        balustrade(f, "stone", x0, x1, BAND, 31.5, -.4, 9, .01, .25, .36, simple=True)
    for x in xs:
        column(m, "stone", f.spot(x, -.5), f.way, 31.5, 37.9, .33, sides=8, simple=True)
    f.plate("stone", s.box(0, 37.9, w, WALL_TOP))
    balustrade(f, "stone", 0, w, LEDGE, TOP_RAIL, -.12, 3.3, .8, .3, .85, simple=True)
    f.box("leaded", mid - .6, mid + .6, 40.2, 41.7, -1.5, -1.45, (0, 1, 3, 4, 5))
    dormer(f, mid)
    # The two long sides. The gallery is open at their outer ends.
    for x, y, end in ((p0, a, 1), (b, p1, 0)):
        g = Face(m, x, y)
        t = g.size
        lo, hi = (0, t - deep) if end else (deep, t)
        c = (lo + hi) / 2 + (.3 if end else -.3)
        holes = []
        venetian(g, holes, c)
        window(g, holes, c, ("arch",))
        g.plate("stone", s.box(lo, 29.9, hi, WALL_TOP).difference(s.union_all(holes)))
        g.plate("stone", s.box(0, SHOWN, t, 29.9).difference(s.union_all(holes)))
        g.plate("stone", s.box(0, DEPTH, t, SHOWN))
        g.plate("stone", s.box(0 if not end else hi, 37.9, lo if not end else t, WALL_TOP))
        e = hi if end else 0
        g.box("stone", e, e + deep, BAND, 31.5, -.25, 0, (0, 3, 5))
        aedicule(g, c)
        dormer(g, c)
        for q in (-1, 1):
            balustrade(g, "stone", *((0, c - 2.5) if q < 0 else (c + 2.5, t)), LEDGE, TOP_RAIL, -.12, 3.4, .8, .3, .85, simple=True)
        dentils(g)
    dentils(f)


def full():
    m = model(*NAMES)
    west, east = turned_by(WEST_X, SOUTH_Y), turned_by(EAST_X, SOUTH_Y)
    # South, on both sides of the front.
    axes, big = (3.9, 7.4, 10.9, 19.9, 23.4, 27.0), (15.5,)
    a = AXIS - SIDE
    dentils(side(m, west, turned_by(a, SOUTH_Y), axes, big, (1, 0)))
    size = EAST_X - AXIS - SIDE
    dentils(side(m, turned_by(AXIS + SIDE, SOUTH_Y), east, [size - x for x in axes[::-1]], [size - x for x in big], (0, 1)))
    # East.
    f = Face(m, east, CURVE_EAST[0])
    step = [3.4, 6.9, 10.3, 19.0, 22.4, 25.9, 29.4, 38.0, 41.4]
    dentils(side(m, east, CURVE_EAST[0], [x for x in step if x < f.size - 1.4], (14.65, 33.7), (1, 1)))
    for a, b in zip(CURVE_EAST, CURVE_EAST[1:]):
        g = side(m, a, b, (), (), (0, 0), top=False)
        dentils(g)
    for k in (1, 3, 4):                     # single windows on the curve
        g = Face(m, CURVE_EAST[k], CURVE_EAST[k + 1])
        for z0, z1 in SMALL:
            g.box("leaded", g.size / 2 - .6, g.size / 2 + .6, z0, z1, 0, .05, (0, 1, 3, 4, 5))
            g.relief("stone", s.box(g.size / 2 - .8, z0 - .2, g.size / 2 + .8, z1 + .2).difference(s.box(g.size / 2 - .6, z0, g.size / 2 + .6, z1)), 0, .1)
    # North.
    for a, b, axes, big, ends in ((CURVE_EAST[-1], WING_EAST[0], (2.2, 5.7, 16.7, 20.2), (11.2,), (0, 0)), (WING_EAST[-1], WING_WEST[0], (3.1, 6.6, 16.3, 19.8), (11.45,), (0, 0)),
                                  (CURVE_WEST[-1], CORNER[0], (9.7,), (4.2,), (0, 1)), (CORNER[0], CORNER[1], (), (3.13,), (1, 1))):
        dentils(side(m, a, b, axes, big, ends, 3.6, ("lower", "upper")))
    for a, b in zip([WING_WEST[-1], *CURVE_WEST], CURVE_WEST):
        g = side(m, a, b, (), (), (0, 0), top=False)
        dentils(g)
    quoins(Face(m, WING_WEST[-1], CURVE_WEST[0]), 0, BAND, WALL_TOP)
    quoins(Face(m, CURVE_WEST[-1], CORNER[0]), 0, BAND, WALL_TOP)
    g = Face(m, CURVE_WEST[1], CURVE_WEST[3])
    for z0, z1 in SMALL:                    # the window in the hollow corner
        g.box("leaded", g.size / 2 - .6, g.size / 2 + .6, z0, z1, -.4, .1, (0, 1, 4))
    # West, on both sides of the round bay.
    top, bottom = np.array(CORNER[1]), turned_by(WEST_X, 14.7)
    g = Face(m, top, bottom)
    g = side(m, top, bottom, [g.size - x for x in (39.2, 35.7, 25.1, 21.6, 18.2, 9.5, 6.2, 2.8) if x < g.size - 1.2], [g.size - 30.4, g.size - 13.9], (1, 0))
    dentils(g)
    dentils(side(m, turned_by(WEST_X, -6.3), west, (2.8, 6.2, 9.5, 18.2, 21.6, 25.1), (13.9,), (0, 1)))
    cut = OUTLINE.tolist()
    n = len(cut)
    wing = [k for k in range(n) if any(np.allclose(cut[k], q) for q in (WING_EAST[1], WING_WEST[1]))]
    band(m, "stone", OUTLINE, [(0, 29.65), (.14, 29.75), (.14, BAND - .3), (.3, BAND - .2), (.3, BAND), (0, BAND)], True)
    band(m, "stone", OUTLINE, CORNICE, True)
    roofs(m)
    front(m)
    round_bay(m)
    for ring in (WING_EAST, WING_WEST):
        north_wing(m, ring)
    return m


def far():
    m = model(*NAMES)
    A = lambda x, y: turned_by(AXIS + x, y)
    line = path(s.Polygon(OUTLINE).simplify(.5))
    band(m, "stone", line, [(0, DEPTH), (0, WALL_TOP), (.6, LEDGE), (0, LEDGE), (0, TOP_RAIL), (-.4, TOP_RAIL), (-.4, LEDGE), (-1.5, LEDGE)], True)
    roofs(m, True)
    wing = [np.array(q) for q in (WING_EAST[1], WING_EAST[2], WING_WEST[1], WING_WEST[2])]
    for a, b in zip(line, np.roll(line, -1, axis=0)):    # the rows of windows, and the shade behind the columns
        f = Face(m, a, b)
        if any(np.allclose(a, q) for q in wing[::2]):
            f.plate("stone:dark", s.box(.9, 31, f.size - .9, 37.7), .06)
            for x in (.45, 1.4, 3.65, f.size - 3.65, f.size - 1.4, f.size - .45):
                f.plate("stone", s.box(x - .33, 31, x + .33, 37.9), .12)
            continue
        n = int(f.size / 3.5)
        for k in range(n):
            c = (k + .5) * f.size / n
            for z0, z1 in (LOWER, UPPER):
                f.plate("leaded", s.box(c - .66, z0, c + .66, z1), .06)
            if k % 2 == 0 and f.size > 12:
                f.box("stone", c - .95, c + .95, ATTIC, 44.9, -4, -1.5, (0, 4))
    # The front block.
    solid(m, "stone", s.Polygon([A(-SIDE, -47.2), A(SIDE, -47.2), A(SIDE, -34.5), A(-SIDE, -34.5)]), DEPTH, TOP_RAIL, "lead")
    solid(m, "stone", s.Polygon([A(-9.65, -50.45), A(9.65, -50.45), A(9.65, -46.6), A(-9.65, -46.6)]), SHOWN, 30.3)
    f = Face(m, A(-9.65, -50.45), A(9.65, -50.45))
    f.plate("leaded", arch(9.65, 1.3, SHOWN, 28.75, 5), .06)
    for x in (3.72, 6.98):
        for q in (-1, 1):
            f.plate("leaded", s.box(9.65 + q * x - .6, 27.5, 9.65 + q * x + .6, 29), .06)
            f.plate("leaded", s.box(9.65 + q * x - .6, 24.4, 9.65 + q * x + .6, 26), .06)
    for x in (2.04, 5.4, 8.68):
        for q in (-1, 1):
            f.box("stone", 9.65 + q * x - .45, 9.65 + q * x + .45, SHOWN, 29.4, 0, .9, (0, 4))
    back = Face(m, A(-9.6, -47.25), A(9.6, -47.25))
    back.plate("stone:dark", s.box(0, 30.3, back.size, 37.55), 0)
    for x in (9.28, 8.32, 5.88, 4.87, 2.52, 1.56):
        for q in (-1, 1):
            turned(m, "stone", *f.spot(9.65 + q * x, -.55), [(.36, 30.3), (.32, 37.55)], 4, np.pi / 4)
    solid(m, "stone", s.Polygon([A(-9.75, -50.45), A(9.75, -50.45), A(9.75, -47), A(-9.75, -47)]), 37.55, 38.9)
    flat(m, "stone", s.Polygon([A(-9.75, -50.45), A(9.75, -50.45), A(9.75, -47), A(-9.75, -47)]), 37.55, False)
    y0, y1, h, foot, peak = -51.1, -33.5, 10.4, 38.9, 42.5
    m.add("stone", [[at(*A(-h, y0), foot), at(*A(h, y0), foot), at(*A(0, y0), peak)]])
    for q in (-1, 1):
        quad(m, "lead", at(*A(q * h, y0), foot), at(*A(q * h, y1), foot), at(*A(0, y1), peak), at(*A(0, y0), peak), [*(A(q * 5, 0) - A(0, 0)), 9])
    turned(m, "stone", *A(0, -47.6), [(.2, 41.8), (.12, 55.3), (0, 55.4)], 4)
    # The round bay.
    mid, r = np.array(turned_by(-39.75, 4.4)), 5.25
    solid(m, "stone", s.Polygon([turned_by(*q) for q in ((WEST_X + .3, -6.3), (WEST_X + .3, 14.7), (-39.55, 14.7), (-39.55, -6.3))]), DEPTH, TOP_RAIL, "lead")
    solid(m, "stone", s.Point(mid).buffer(r, quad_segs=3), DEPTH, BAND)
    turned(m, "stone:dark", *mid, [(r - 1.2, BAND), (r - 1.2, 37.9)], 12)
    solid(m, "stone", s.Point(mid).buffer(r + .2, quad_segs=3), 37.9, TOP_RAIL, "lead")
    flat(m, "stone", s.Point(mid).buffer(r + .2, quad_segs=3), 37.9, False)
    axis = np.arctan2(*(np.array(turned_by(-1, 0)))[::-1])
    for q in np.linspace(.2, .8, 6):
        t = axis - np.pi / 2 + np.pi * q
        turned(m, "stone", *(mid + (r - .45) * np.array([np.cos(t), np.sin(t)])), [(.36, BAND), (.32, 37.9)], 4)
    return m


if __name__ == "__main__":
    for make, file in ((full, "bank-of-england-offices.glb"), (far, "bank-of-england-offices-far.glb")):
        make().save(HERE / file)
