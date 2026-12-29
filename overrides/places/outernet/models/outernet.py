"""Outernet, the dark blocks with golden shutters south of Centre Point. OSM way/1083568906, from E529862 N181292, gives the
plan: a tall block with an open hall in the west, a lower one with an arcade in the east, a lane between them and a bridge
over its south end. The 1 m survey gives the roofs: 49.7 m above the sea for the frame of the tall block, 53.6 m for the
roof on it, 41.8 m and 45.3 m in the east, with the ground at 25.2 m. The photo of Charing Cross Road at night, with a
fitted camera, gives the bays, the sills and the windows of the west front, and the photo from the air gives the roofs.
Not in any photo, so guessed: the two fronts to the lane, and the depth of the hall, the lobby and the shops.
The screens stay blank. The signs are left out."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model, Wall

MATERIALS = {"dark": (0x585A5F, .25, .55), "granite": (0x424448, .1, .35), "gold": (0xCDB27C, .35, .42), "glass": (0x53636E, .5, .12),
             "screen": (0xD9DBDB, 0, .6), "roof": (0xA9A69F, 0, .9), "bronze": (0xA98F72, .3, .45)}
E0, N0 = 529862, 181292
p = lambda e, n: (529000 + e - E0, 181000 + n - N0)
NW, SW, SE, SE2, NE = p(845.64, 305.28), p(854.3, 268.6), p(883.08, 288.62), p(883.4, 291.0), p(867.69, 311.68)
MAIN = [NW, SW, SE, SE2, NE]
EAST = [p(871.3, 313.0), p(881.29, 299.75), p(886.37, 293.02), p(888.75, 292.95), p(900.49, 302.48), p(887.81, 317.68)]
NECK = [p(878.4, 297.7), p(881.35, 299.9), p(883.0, 297.8), p(880.0, 295.6)]
FOOT = -3
CAP, SILL, HEAD, LINTEL, FRAME, TOP = 4.35, 5.8, 15.4, 17.1, 23.0, 24.5     # Of the fronts, from the west front
ROOF, EAST_TOP, EAST_ROOF = 28.4, 16.6, 20.1
RIB = 1.85                                                                  # The dark band round a front
HALL = 14.5                                                                 # The ceiling of the hall. A guess.
DEEP = 2.0                                                                  # From the front to the hall
mid = lambda ring: np.mean(ring, axis=0)


def v(q, h):
    return np.array([q[0], h, -q[1]])


def flat(m, name, shape, h, down=False):
    for t in s.get_parts(s.constrained_delaunay_triangles(shape)):
        c = [v(q, h) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
        m.add(name, [c[::-1] if down else c])


def slab(m, name, ring, y0, y1, top=None, under=None):
    """A prism with a roof, and with an underside where people can see it."""
    m.prism(name, ring, y0, y1, top)
    if under:
        flat(m, under, s.Polygon(ring), y0, True)


def shift(ring, d):
    """The ring with side k moved out by d[k]."""
    ring = np.array(ring, float)
    if s.Polygon(ring).exterior.is_ccw is False:
        raise ValueError("clockwise")
    lines = []
    for k, (a, b) in enumerate(zip(ring, np.roll(ring, -1, axis=0))):
        t = (b-a)/np.linalg.norm(b-a)
        lines.append((a + np.array([t[1], -t[0]])*d[k], t))
    out = []
    for (a, t), (b, u) in zip(lines[-1:] + lines[:-1], lines):
        out.append(tuple(a + t*(np.cross([*(b-a), 0], [*u, 0])[2]/np.cross([*t, 0], [*u, 0])[2])))
    return out


def across(ring, line):
    """The part of a ring to the left of a line of two points."""
    a, b = map(np.array, line)
    t = (b-a)/np.linalg.norm(b-a)
    n = np.array([-t[1], t[0]])
    half = s.Polygon([a-t*99, a+t*99, a+t*99+n*99, a-t*99+n*99])
    part = s.Polygon(ring).intersection(half)
    return list(s.geometry.polygon.orient(part).exterior.coords)[:-1]


def frame(w, top, far, left=RIB, right=RIB, band=1.5, foot=CAP):
    """The dark band with ribs up both sides and over the top. The ribs stand .3 m out."""
    L = w.length
    parts = [(0, left, foot, top), (L-right, L, foot, top), (left, L-right, top-band, top)]
    for a, b, lo, hi in parts:
        if b - a > .01:
            w.box("dark", a, b, lo, hi, -1.2, 0 if far else -.25, (0,) if lo == foot else ())
    if far:
        return
    for a, b in ((0, left), (L-right, L)):
        n = round((b-a)/.46)
        for k in range(n):
            c = a + (k+.5)*(b-a)/n
            w.box("dark", c-.1, c+.1, foot, top, -.25, .04, (4,))
    for k in range(3):
        h = top - band + (k+.5)*band/3
        w.box("dark", left, L-right, h-.1, h+.1, -.25, .04, (4,))


def fins(w, a, b, lo, hi, n, out=.3, wide=.2):
    for k in range(n):
        c = a + (k+.5)*(b-a)/n
        w.box("gold", c-wide/2, c+wide/2, lo, hi, -.45, out)


def shutter(w, a, b, turn, n=5):
    """A folded shutter. It stands further out at one end, which has glass in its side."""
    step = (b-a)/n
    for k in range(n):
        q = k if turn > 0 else n-1-k
        w.box("gold", a+k*step+.04, a+(k+1)*step-.04, SILL-.4, LINTEL-.15, -.25 + .12*q, .35 + .17*q)
    end = b if turn > 0 else a
    w.box("glass", min(end, end+.12*turn), max(end, end+.12*turn), SILL-.2, LINTEL-.3, -1, .35 + .17*(n-1))


def screen_bay(w, a, b, n, shut, far):
    """A blank screen in a golden frame, with fins above it."""
    w.box("gold", a, b, CAP, SILL, -1.3, -.1)
    w.box("gold", a, b, HEAD, LINTEL, -1.3, -.1)
    w.box("screen", a, b, SILL, HEAD, -1.3, -1.1, (0, 1, 3, 4, 5))
    w.box("glass", a, b, LINTEL, FRAME, -1.3, -.9 if not far else -.5, (0, 1, 3, 4, 5))
    if far:
        for i in range(n//2):
            c = a + (2*i+1)*(b-a)/(2*(n//2))
            w.box("gold", c-.25, c+.25, LINTEL, FRAME, -.5, -.1, (0, 1, 4))
        for x, y, _ in shut:
            w.box("gold", x, y, SILL-.4, LINTEL-.15, -1, .6)
        return
    w.box("gold", a, b, FRAME-.12, FRAME, -1, -.05, (1, 4))
    for c in (a, b):
        w.box("gold", c-.06, c+.06, SILL, FRAME, -1.2, -.02, (4,))
    fins(w, a, b, LINTEL-.1, FRAME-.15, n)
    fins(w, a+(b-a)/n/2, b-(b-a)/n/2, LINTEL, FRAME-.15, n-1, -.5, .12)
    for x, y, turn in shut:
        shutter(w, x, y, turn)


def grid(w, name, a, b, lo, hi, d, cols, rows=(), bar=.1, back=.3):
    """Glass with upright bars and with bars across at the heights rows."""
    w.box("glass", a, b, lo, hi, d-back, d, (0, 1, 3, 4, 5))
    for k in range(cols+1):
        c = np.clip(a + (b-a)*k/cols, a+bar/2, b-bar/2)
        w.box(name, c-bar/2, c+bar/2, lo, hi, d-.05, d+.12, (0, 1, 4))
    for h in rows:
        w.box(name, a, b, h-bar/2, h+bar/2, d-.05, d+.08, (3, 4, 5))


def window_bay(w, a, b, far):
    """The south bay of the west front: slanting golden panels with windows between them, and a wide window above."""
    w.box("gold", a, b, CAP, SILL-.15, -1.3, -.1)
    w.box("gold", a, b, 15.24, 16.35, -1.3, -.1)
    w.box("glass", a, b, SILL-.15, 15.24, -1.3, -.55, (0, 1, 3, 4, 5))
    w.box("gold", a, b, 21.6, FRAME, -1.3, -.3)
    edges = [(a, 27.24), (28.32, 29.75), (30.73, 32.23), (33.4, 34.88)]
    for x, y in edges:
        at = w.at
        lo, hi = SILL-.15, 15.24
        w.m.hexa("gold", [at(x, lo, -.12), at(y, lo, -.5), at(y, lo, -.7), at(x, lo, -.7),
                          at(x, hi, -.12), at(y, hi, -.5), at(y, hi, -.7), at(x, hi, -.7)], (0, 1, 4))
    if far:
        w.box("glass", a, b, 16.35, 21.6, -1.3, -.8, (0, 1, 3, 4, 5))
        return
    for h in (8.1, 10.4, 12.8):
        w.box("dark", a, b, h-.05, h+.05, -.6, -.5, (4,))
    grid(w, "dark", a+1.4, b, 16.35, 21.6, -.95, 8, (19,))
    w.box("gold", a, a+1.4, 16.35, 21.6, -1.3, -.8)
    w.box("gold", b-.06, b+.06, 16.35, FRAME, -1.2, -.02, (4,))


def ground(w, spans, far, hi=CAP, deep=DEEP):
    """What stands on the pavement: closed parts of black granite or dark glass. spans has (from, to, material)."""
    for a, b, name in spans:
        w.box(name, a, b, FOOT, hi, -deep, -.15 if name == "granite" else -.35, (0, 1))
        if name == "glass" and not far:
            n = max(1, round((b-a)/1.5))
            for k in range(n+1):
                c = np.clip(a + (b-a)*k/n, a+.06, b-.06)
                w.box("granite", c-.06, c+.06, FOOT, hi, -.36, -.22, (0, 1, 4))
            w.box("granite", a, b, 2.9, 3.05, -.36, -.24, (4,))


def side_wall(w, a, b, top, far, band):
    """The fronts to the lane: dark metal with upright golden panels. A guess."""
    w.box("dark", a, b, CAP, top-band, -1.3, -.4, (3, 5))
    n = max(2, round((b-a)/2.6))
    for k in range(n):
        x, y = a + (b-a)*(k+.12)/n, a + (b-a)*(k+.55)/n
        w.box("gold", x, y, CAP+.4, top-band-.2, -.4, -.2, (4,))
        w.box("glass", y, a + (b-a)*(k+.95)/n, SILL, top-band-.6, -.4, -.3, (4,))


def tall(m, far):
    west, south, east, north = (Wall(m, a, b, mid(MAIN)) for a, b in ((NW, SW), (SW, SE), (SE2, NE), (NE, NW)))
    core = shift(MAIN, [-1.2]*5)
    # The hall: its walls, the back wall in the south, and the ceiling. All of them are screens.
    inner = shift(MAIN, [-DEEP]*5)
    u = (np.array(NE)-NW)/np.linalg.norm(np.array(NE)-NW)
    start = np.array(west.at(24.9, 0, 0))[[0, 2]]*[1, -1]
    room = across(inner, (start, start+u))
    behind = across(core, (start+u, start))
    slab(m, "dark", behind, FOOT, HALL)
    slab(m, "dark", core, HALL, TOP, "roof", "screen")
    # The screen on the back wall comes down to .5 m above the floor.
    hit = s.LineString([start, start+u*60]).intersection(s.Polygon(inner)).coords
    back = Wall(m, hit[0], hit[-1], start - np.array([-u[1], u[0]])*5)
    back.box("screen", .1, back.length-.1, .7, HALL, -.02, .12, (1, 4))
    # The other three walls start above the doors.
    sides = [(west, 0, 25.0), (east, 0, east.length), (north, 0, north.length)]
    for w, x, y in sides:
        w.box("dark", x+1.1, y-1.1 if w is not west else y, CAP, HALL, -DEEP, -1.15, (1,))
        w.box("screen", x+DEEP, y-DEEP if w is not west else y, CAP+.35, HALL, -DEEP-.1, -DEEP, (1, 2))
    # The openings of the hall, with their piers.
    L = north.length
    ground(west, [(0, 1.95, "granite"), (6.6, 8.6, "granite"), (8.6, 10.8, "glass"), (10.8, 11.6, "granite"),
                  (20.4, 21.9, "granite"), (21.9, 24.5, "glass"), (24.5, 25.4, "granite")], far)
    ground(west, [(25.4, 34.6, "glass"), (34.6, west.length, "granite")], far, deep=1.4)
    ground(north, [(0, 2.0, "granite"), (3.2, 5.4, "granite"), (L-3.6, L-DEEP+.05, "granite")], far)
    ground(east, [(0, 7.5, "granite"), (10.5, 15.0, "granite"), (18.0, east.length-DEEP+.05, "granite")], far)
    ground(south, [(0, south.length, "granite")], far, deep=1.4)
    if not far:
        for w, x in ((west, 2.9), (west, 12.2), (north, 6.0), (north, L-4.2)):
            w.box("bronze", x-.25, x+.25, FOOT, CAP, -DEEP, -.7, (0, 1))
    frame(west, TOP, far)
    frame(south, TOP, far, right=.9)
    frame(north, TOP, far)
    frame(east, TOP, far, left=.6)
    screen_bay(west, RIB, 10.75, 8, [(8.3, 10.6, 1)], far)
    screen_bay(west, 11.6, 24.5, 11, [(21.0, 24.2, 1)], far)
    window_bay(west, 25.35, 35.95, far)
    for x in (11.17, 24.93):
        west.box("gold", x-.43, x+.43, 0 if x > 20 else CAP, FRAME, -1.3, .02)
    screen_bay(north, RIB, L-RIB, 17, [(2.1, 5.2, -1), (L-4.6, L-2.0, 1)], far)
    # The south front is one wide window in a golden frame.
    a, b = RIB, south.length-.9
    south.box("gold", a, b, CAP, SILL, -1.3, -.1)
    if far:
        south.box("glass", a, b, SILL, FRAME, -1.3, -.5, (0, 1, 3, 4, 5))
        for k in range(8):
            c = a + (b-a)*(k+.5)/8
            south.box("gold", c-.3, c+.3, SILL, FRAME, -.5, -.3, (0, 1, 4))
    else:
        grid(south, "dark", a, b, SILL, FRAME, -.8, 24, (9.6, 13.4, 17.2, 20.4))
        fins(south, a, b, SILL, FRAME, 24, -.15, .12)
    side_wall(east, .6, east.length-RIB, TOP, far, 1.5)


def tall_roof(m, far):
    """The glass storey under a pale roof that ends in a point over each corner. The corner in the south-west is cut off and
    has a terrace with a low dark shed. All corners come from the photo from the air."""
    edge = [NW, p(852.6, 279.6), p(855.1, 281.6), p(861.2, 273.9), SE, SE2, NE]
    room = [tuple(q) for q in np.asarray(s.Polygon(edge).buffer(-1.0, join_style="mitre").exterior.coords)[:-1]]
    slab(m, "glass", room, TOP, ROOF-.45)
    lip = [tuple(q) for q in np.asarray(s.Polygon(edge).buffer(-.45, join_style="mitre").exterior.coords)[:-1]]
    slab(m, "roof", lip, ROOF-.45, ROOF, under="roof")
    if not far:
        ring = np.asarray(s.geometry.polygon.orient(s.Polygon(room)).exterior.coords)
        for a, b in zip(ring, ring[1:]):
            w = Wall(m, a, b, mid(room))
            n = max(1, round(w.length/1.6))
            for k in range(n):
                w.box("dark", w.length*k/n-.04, w.length*k/n+.04, TOP, ROOF-.45, -.02, .06, (0, 1, 4))
    # The skylight leans on the wall of the plant.
    w0, s0, e0, n0 = p(852.8, 296.7), p(862, 292.9), p(872.3, 301.1), p(867.1, 309.2)
    hi = 30.3
    for tri in ([v(w0, ROOF), v(s0, hi), v(e0, hi)], [v(w0, ROOF), v(e0, hi), v(n0, ROOF)],
                [v(w0, ROOF), v(s0, ROOF), v(s0, hi)], [v(e0, ROOF), v(n0, ROOF), v(e0, hi)]):
        c = np.cross(tri[1]-tri[0], tri[2]-tri[0])
        out = np.mean(tri, axis=0) - v(mid([w0, s0, e0, n0]), ROOF+.6)
        m.add("glass", [tri if np.dot(c, out) > 0 else tri[::-1]])
    slab(m, "roof", [s0, p(863.2, 279.5), p(878.3, 291.6), e0], ROOF, hi)
    if not far:
        for q in ((866, 288), (869.5, 291), (873, 293.5)):
            c = np.array(p(*q))
            slab(m, "dark", [tuple(c+d) for d in ((-1.4, -.9), (1.4, -.9), (1.4, .9), (-1.4, .9))], hi, hi+.7)
        # Solar panels along the west and the south edge.
        for a, b, n in ((p(848.6, 303), p(853.8, 284.5), 9), (p(850, 304.6), p(864, 308.7), 6), (p(862.6, 277.4), p(879.5, 289.3), 9)):
            t = (np.array(b)-a)/np.linalg.norm(np.array(b)-a)
            o = np.array([-t[1], t[0]])
            for k in range(n):
                c = np.array(a) + (np.array(b)-a)*(k+.5)/n
                slab(m, "dark", [tuple(c + t*x + o*y) for x, y in ((-.55, -.8), (.55, -.8), (.55, .8), (-.55, .8))], ROOF, ROOF+.2)
    shed = [p(853.4, 279.0), p(855.6, 271.2), p(859.8, 273.6), p(855.3, 279.8)]
    slab(m, "dark", shed, TOP, TOP+2.7)
    if not far:
        west = Wall(m, NW, SW, mid(MAIN))
        west.box("glass", 27.5, 37.2, TOP, TOP+1.1, -.75, -.65)


def low(m, far):
    """The east block. An arcade runs through it, along the lane, from the square to Denmark Place."""
    a, b, c, d, e, f = EAST
    north, west, south, east = (Wall(m, x, y, mid(EAST)) for x, y in ((a, f), (a, b), (d, e), (e, f)))
    t = west.along
    o = -west.out
    off = lambda x, y: tuple(np.array(a) + o*x + t*y)
    body = s.Polygon(shift(EAST, [-.9, -.9, -.9, -.9, 0, -.9]))
    lobby = s.Polygon([north.at(q, 0, w)[[0, 2]]*[1, -1] for q, w in ((2.2, 3), (15.2, 3), (15.2, -4.2), (2.2, -4.2))])
    lane = s.Polygon([off(4.2, -9), off(10.2, -9), off(10.2, 40), off(4.2, 40)])
    room = s.union_all([lobby, lane])
    H = 6.4
    for part in s.get_parts(body.difference(room)):
        if part.area > .3:
            slab(m, "granite", list(part.exterior.coords)[:-1], FOOT, H)
    ring = list(s.geometry.polygon.orient(body).exterior.coords)[:-1]
    slab(m, "dark", ring, H, EAST_TOP, "roof", "screen")
    # The fronts close the arcade above the doors.
    for w, x, y in ((north, 2.2, 15.2), (south, 2.0, 9.4)):
        w.box("granite", x-.3, y+.3, CAP-.05, H+.1, -1.2, -.5)
    # Screens on both walls of the arcade.
    for x, turn in ((4.2, 1), (10.2, -1)):
        q0, q1 = off(x, 6.0), off(x, 18.6)
        w = Wall(m, q0, q1, off(x - turn*3, 10))
        for g, h in ([(0, 12.6)] if turn < 0 else [(0, 5.4), (7.0, 9.0), (10.6, 12.6)]):
            w.box("screen", g, h, .5, H, -.05, .1, (1, 4))
    band = 1.3
    ground(north, [(0, 2.2, "granite"), (15.2, north.length, "granite")], far, deep=1.2)
    if not far:
        north.box("glass", 13.2, 15.2, FOOT, CAP, -1.1, -.8, (0, 1))
        for x in (6.4, 10.9):
            north.box("bronze", x-.2, x+.2, FOOT, CAP, -1.1, -.6, (0, 1))
    frame(north, EAST_TOP, far, 1.7, 2.0, band)
    frame(south, EAST_TOP, far, 1.5, 1.5, band)
    frame(west, EAST_TOP, far, 1.7, .1, band)
    x, y = 1.7, north.length-2.0
    north.box("gold", x, y, CAP, SILL+.05, -1.3, -.05)
    head = EAST_TOP-band
    if far:
        north.box("glass", x, y, SILL, head, -1.3, -.8, (0, 1, 3, 4, 5))
        for k in range(6):
            g = x + (y-x)*(k+.55)/6
            north.box("gold", g-.25, g+.25, SILL, head, -.8, .3, (0, 1, 4))
        south.box("glass", 1.5, south.length-1.5, SILL, head, -1.2, -.7, (0, 1, 3, 4, 5))
        south.box("gold", 1.5, south.length-1.5, 9.8, 11, -1, -.3)
    else:
        grid(north, "dark", x, y, SILL, head, -.9, 12, (8.6,))
        north.box("dark", x, y, 7.9, 8.6, -1, -.8, (4,))
        for g in (x, y):
            north.box("gold", g-.08, g+.08, SILL, head+.1, -1.2, .02, (4,))
        north.box("gold", x, y, head-.1, head+.05, -1, .02, (4,))
        fins(north, x, y, SILL-.1, head-.1, 6, .75, .22)
        grid(south, "dark", 1.5, south.length-1.5, SILL, head, -.7, 8, (10.4,))
        for lo, hi in ((CAP, SILL), (9.8, 11)):
            south.box("gold", 1.5, south.length-1.5, lo, hi, -1.2, -.3)
        fins(south, 1.5, south.length-1.5, SILL, head, 6, -.1, .16)
    side_wall(west, 1.7, west.length-.1, EAST_TOP, far, band)
    if far:
        south.box("gold", 1.5, south.length-1.5, CAP, SILL, -1.2, -.3)
    # The upper storey stands back behind a terrace with plants.
    up = [off(1.2, 6.2), off(1.2, 17.4), p(888.4, 294.0), p(899.4, 302.9), p(894.2, 309.3)]
    up = list(s.geometry.polygon.orient(s.Polygon(up)).exterior.coords)[:-1]
    slab(m, "glass", up, EAST_TOP, EAST_ROOF-.35)
    slab(m, "roof", [tuple(q) for q in np.asarray(s.Polygon(up).buffer(.35, join_style="mitre").exterior.coords)[:-1]],
         EAST_ROOF-.35, EAST_ROOF, under="roof")
    slab(m, "dark", NECK, 4.2, 15.6, "roof", "dark")
    if not far:
        north.box("glass", .6, north.length-.4, EAST_TOP, EAST_TOP+1, -.8, -.7)
        # The open gates of the lane.
        for w, q in ((west, .3), (Wall(m, NE, SE2, mid(MAIN)), 4.2)):
            w.box("gold", q, q+1.7, .1, 3.9, -.1, .12)


def build(far=False):
    m = Model(MATERIALS)
    tall(m, far)
    tall_roof(m, far)
    low(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "outernet.glb")
    build(True).save(here / "outernet-far.glb")
