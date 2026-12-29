"""Ilona Rose House, a stack of terraces in pink and grey between Charing Cross Road and Greek Street. OSM way/1149527312,
from E529830 N181170, gives the plan. The 1 m survey, flown when the frame was up, gives the terraces, about one floor to
each step from 34 m to 61 m above the sea, and the roof at 65.9 m. The photo of Charing Cross Road looking north of May
2026, with a fitted camera, gives the east front: 12 bays of 3 m, the dark frieze, the grey floor, the pink floors of 3.9 m
and the covered pavement below. The photo from the air of July 2026 gives the pale upper floors, the pink lower ones, the
cornices, the gardens and the roof of solar panels.
Not in any photo, so guessed: the front to Manette Street, which repeats the east front, the shops, and how far the shops
stand back. The roses of the frieze are plain lozenges."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model, Wall

MATERIALS = {"pink": (0xA88986, 0, .9), "pale": (0xA9AAA7, 0, .9), "metal": (0x55585A, .25, .5), "glass": (0x5B6D74, .5, .12),
             "bronze": (0x8A765A, .4, .45), "roof": (0xAFA99C, 0, .9), "solar": (0x3E444C, .2, .4), "plant": (0x5C7040, 0, 1)}
E0, N0, SEA = 529830, 181170, 24.39
O = np.array([800.13, 181.16])
X = np.array([51.71, 20.17])/np.hypot(51.71, 20.17)
Y = np.array([X[1], -X[0]])


def at(x, y):
    """x runs east along Manette Street from the north-west corner, y runs south from it."""
    q = O + X*x + Y*y
    return 529000 + q[0] - E0, 181000 + q[1] - N0


p = lambda e, n: (529000 + e - E0, 181000 + n - N0)
NE, SE = p(851.84, 201.33), p(861.8, 166.75)
OUT = s.Polygon([p(800.13, 181.16), p(815.86, 139.36), p(831.92, 147.55), p(850.99, 159.53), p(860.22, 165.7), SE, NE])
FOOT = -4
FRIEZE, GREY, PINK = 5.1, 6.1, 9.1             # The bottom of the frieze, of the grey floor and of the pink floors, on 24.4 m
FLOOR = 3.9
# The terraces: west, east, north and south edge and the height above the sea. An edge at 99 or -9 is that of the plan.
STEPS = [(-9, 99, -9, 99, 33.5), (8, 99, 27, 99, 41.4), (-9, 99, -9, 28, 45.3), (16, 99, 27, 99, 45.3), (2.6, 99, -9, 36.3, 49.2),
         (25.5, 99, 27, 99, 49.2), (1.8, 99, 4.6, 26.4, 53.0), (20, 99, -9, 37, 53.0), (15, 99, 27, 36, 53.0)]
UP = [(7.8, 48, 4.6, 29, 57.0), (19.6, 51.2, 2.4, 34, 61.0)]
FLOORS = [33.5, 37.4, 41.4, 45.3, 49.2, 53.0, 57.0, 61.0]


def v(q, h):
    return np.array([q[0], h, -q[1]])


def slab(m, name, shape, y0, y1, top=None, under=None):
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .3:
            m.prism(name, list(s.geometry.polygon.orient(part).exterior.coords)[:-1], y0, y1, top)
            if under:
                for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                    m.add(under, [[v(q, y0) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]][::-1]])


def wall(m, a, b):
    t = np.array(b) - a
    return Wall(m, a, b, np.array(a) + t/2 + np.array([-t[1], t[0]]))


def region(steps):
    parts = []
    for x0, x1, y0, y1, *_ in steps:
        parts.append(s.Polygon([at(x0, y0), at(x0, y1), at(x1, y1), at(x1, y0)]))
    return s.union_all(parts).intersection(OUT).buffer(-.05, join_style="mitre").buffer(.05, join_style="mitre")


def storey(w, lo, hi, name, far, front):
    """One floor: windows between piers with a deep side, under a thin pale ledge."""
    L = w.length
    if L < 2:
        w.box(name, 0, L, lo, hi, -.4, 0, (0, 4))
        return
    n = max(1, round(L/3.0 if front else L/3.5))
    step, wide = L/n, 1.25
    if far:                                         # One wide pane for two windows
        w.box(name, 0, L, lo, hi, -.4, 0, (0, 1, 3, 4, 5))
        n = max(1, round(n/2))
        for k in range(n):
            c = (k+.5)*L/n
            w.box("glass", c-1.2, c+1.2, lo+.3, hi-.7, -.1, .02, (0, 1, 3, 4, 5))
        return
    foot, head = (.1, .75) if front else (.7, .7)
    for k in range(n):
        a = k*step
        x = a + (step-wide)/2 + (.25 if front else 0)
        w.box("glass", x, x+wide, lo+foot, hi-head, -.6, -.4, (0, 1, 3, 4, 5))
        w.box("metal", x+wide*.62, x+wide*.62+.1, lo+foot, hi-head, -.5, -.33, (0, 1, 4))
        w.box(name, a, x, lo, hi, -.6, 0, (0, 1, 4))
        w.box(name, x+wide, a+step, lo, hi, -.6, 0, (0, 1, 4))
        w.box(name, x, x+wide, hi-head, hi, -.6, -.22, (1, 3, 4, 5))
        w.box(name, x, x+wide, lo, lo+foot, -.6, -.1, (0, 3, 4, 5))
        if front:                                       # The rounded edge of a pier
            w.box(name, x+wide+.25, a+step, lo, hi-.2, 0, .12, (0, 4))
        else:
            w.box("pale", x-.15, x+wide+.15, hi-head, hi-head+.14, 0, .12, (4,))
    w.box("pale", 0, L, hi-.12, hi, 0, .28 if front else .2, (4,))


def solid(m, name, shape, y0, y1, far):
    """A flat shape with holes, pushed up from y0 to y1."""
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < .1:
            continue
        part = s.geometry.polygon.orient(part.simplify(.02))
        for ring in [part.exterior, *part.interiors]:
            c = np.asarray(ring.coords)
            for a, b in zip(c, c[1:]):
                m.add(name, [[v(a, y0), v(b, y0), v(b, y1)], [v(a, y0), v(b, y1), v(a, y1)]])
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = [np.asarray(q) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
            m.add(name, [[v(q, y1) for q in c]] + ([] if far else [[v(q, y0) for q in c[::-1]]]))


def cornice(m, shape, higher, h, name, far):
    """A parapet with a cornice round the part of a floor that is a terrace. It does not reach over the shop next door."""
    party = s.LineString([p(831.92, 147.55), p(850.99, 159.53), p(860.22, 165.7), SE])
    room = OUT.buffer(.6, join_style="mitre").difference(party.buffer(.9)).union(OUT)
    ring = shape.buffer(.45, join_style="mitre").difference(shape.buffer(-.35, join_style="mitre")).intersection(room)
    if higher is not None:
        ring = ring.difference(higher.buffer(.46, join_style="mitre"))
    solid(m, name, ring.buffer(-.04, join_style="mitre").buffer(.04, join_style="mitre"), h-.3, h+.75, far)


def bushes(m, spots, h, seed):
    rnd = np.random.default_rng(seed)
    for x, y in spots:
        q = np.array(at(x + rnd.uniform(-.4, .4), y + rnd.uniform(-.4, .4)))
        r, g = rnd.uniform(.7, 1.1), rnd.uniform(1.0, 2.8)
        low = [tuple(q + r*np.array([np.cos(u), np.sin(u)])) for u in np.linspace(0, 2*np.pi, 7)[:-1]]
        for a, b in zip(low, low[1:] + low[:1]):
            m.add("plant", [[v(a, h), v(b, h), v(b, h+g*.6)], [v(a, h), v(b, h+g*.6), v(a, h+g*.6)], [v(a, h+g*.6), v(b, h+g*.6), v(q, h+g)]])


def sides(shape):
    """Every wall of a shape, with the way that it faces: E, N, W or S."""
    for part in s.get_parts(shape):
        ring = np.asarray(s.geometry.polygon.orient(part.simplify(.05)).exterior.coords)
        for a, b in zip(ring, ring[1:]):
            t = (b-a)/max(np.linalg.norm(b-a), 1e-9)
            o = np.array([t[1], -t[0]])
            face = "E" if o@X > .8 else "W" if o@X < -.8 else "S" if o@Y > 0 else "N"
            yield tuple(a), tuple(b), face


def tower(m, far):
    """The floors above the shops, each band as wide as the terraces that reach over it."""
    party = s.LineString([p(831.92, 147.55), p(850.99, 159.53), p(860.22, 165.7), SE])
    before = None
    for k, (lo, hi) in enumerate(zip([GREY+SEA] + FLOORS[:-1], FLOORS)):
        shape = region([q for q in STEPS + UP if q[4] >= hi-.1])
        lo, hi = lo-SEA, hi-SEA
        slab(m, "roof", shape.buffer(-.55, join_style="mitre"), lo-.1, hi, "roof")
        higher = region([q for q in STEPS + UP if q[4] > hi+SEA+.1]) if k < len(FLOORS)-1 else None
        for a, b, face in sides(shape):
            w = wall(m, a, b)
            mid = (np.array(a)+b)/2
            if party.distance(s.Point(mid)) < .6 and face == "S" and w.length > 1:
                # A plain wall towards the shop next door.
                w.box("pale", 0, w.length, lo, hi, -.6, 0, (0, 1, 3, 4, 5) if far else (0, 4))
                continue
            street = face in "EN" and OUT.exterior.distance(s.Point(mid)) < .3
            south = (mid + [E0-529000, N0-181000] - O)@Y > 30
            # The low floors are pink, and so are the fronts to the streets and the blocks in the south up to 53 m.
            name = "metal" if k == 0 and street else "pink" if hi < 21 or (hi < 29 and (street or south)) else "pale"
            storey(w, lo, hi, name, far, street)
        terrace = shape if higher is None else shape.difference(higher.buffer(.3, join_style="mitre"))
        zone = lambda y0, y1: s.Polygon([at(-9, y0), at(-9, y1), at(70, y1), at(70, y0)])
        for y0, y1, name in ((-9, 30, "pale" if hi > 21 else "pink"), (30, 60, "pink" if hi < 29 else "pale")):
            part = shape.intersection(zone(y0, y1))
            if terrace.area > .5 and part.area > .5:
                cut = higher if higher is not None else s.Polygon()
                cornice(m, shape, cut.union(zone(y1, 99) if y0 < 0 else zone(-99, y0)), hi, name, far)


def shops(m, far):
    """The ground floor, with the covered pavement on Charing Cross Road."""
    east = wall(m, SE, NE)
    L = east.length
    deep, start = 3.0, 3.8
    to = lambda q, d: tuple(east.at(q, 0, d)[[0, 2]]*[1, -1])
    walk = s.Polygon([to(start, -deep), to(start, 1), to(L+3, 1), to(L+3, -deep)])
    inner = OUT.difference(walk)
    slab(m, "metal", inner.buffer(-.25, join_style="mitre"), FOOT, FRIEZE)
    slab(m, "metal", OUT.buffer(-.3, join_style="mitre"), FRIEZE, GREY+.05, None, "bronze")
    # The curved bronze ceiling of the covered pavement.
    n = 2 if far else 6
    f = np.linspace(0, 1, n+1)
    line = [(-.3 - (deep-.35)*q, FRIEZE - .95*np.sin(q*np.pi/2)) for q in f]
    for (d0, h0), (d1, h1) in zip(line, line[1:]):
        a, b, c, d = east.at(start, h0, d0), east.at(L-.3, h0, d0), east.at(L-.3, h1, d1), east.at(start, h1, d1)
        tri = np.array([[a, b, c], [a, c, d]])
        m.add("bronze", tri if np.cross(tri[0][1]-tri[0][0], tri[0][2]-tri[0][0])[1] < 0 else tri[:, ::-1])
        # The end of it at Manette Street.
        e = east.at(L-.3, FRIEZE, d1)
        end = np.array([[b, e, c]])
        out = east.at(L+1, 0, 0) - east.at(L, 0, 0)
        if h1 < FRIEZE-.01:
            m.add("bronze", end if np.dot(np.cross(end[0][1]-end[0][0], end[0][2]-end[0][0]), out) > 0 else end[:, ::-1])
    # Shop windows behind it.
    back = wall(m, to(start, -deep-.25), to(L-.3, -deep-.25))
    back.box("glass", .3, back.length-.3, .55, 3.9, -.1, .06, (3, 4, 5))
    for k in range(9):
        c = .2 + k*(back.length-.4)/8
        if not far:
            back.box("metal", c-.12, c+.12, .2, 4.2, 0, .2, (0, 1, 4))
    # The frieze and the panel in the south that comes down to the pavement.
    east.box("metal", 0, start, FOOT, GREY, -.4, 0, (0, 4))
    east.box("metal", start, L, FRIEZE, GREY, -.4, 0, (4,))
    north = wall(m, NE, p(800.13, 181.16))
    north.box("metal", 0, north.length, FRIEZE, GREY, -.4, 0, (4,))
    west = wall(m, p(800.13, 181.16), p(815.86, 139.36))
    west.box("metal", 0, west.length, FRIEZE, GREY, -.4, 0, (4,))
    for w, x0 in ((north, 3.6), (west, 0)):
        n = max(1, round((w.length-x0)/6))
        for k in range(n):
            a, b = x0 + k*(w.length-x0)/n, x0 + (k+1)*(w.length-x0)/n
            w.box("glass", a+.4, b-.4, 1.0, FRIEZE-.5, -.4, -.14, (3, 4, 5))
            w.box("metal", a, a+.4, FOOT, FRIEZE, -.4, 0, (0, 1, 4))
            w.box("metal", b-.4, b, FOOT, FRIEZE, -.4, 0, (0, 1, 4))
            if not far:
                w.box("metal", (a+b)/2-.08, (a+b)/2+.08, .9, FRIEZE-.4, -.2, -.04, (0, 1, 4))
    if far:
        return
    # Lozenges for the roses of the frieze.
    def lozenge(w, c, h, r):
        q = [w.at(c-r, h, .01), w.at(c, h-r, .01), w.at(c+r, h, .01), w.at(c, h+r, .01)]
        tip = w.at(c, h, .16)
        for a, b in zip(q, q[1:] + q[:1]):
            t = np.array([a, b, tip])
            m.add("metal", [t if np.dot(np.cross(t[1]-t[0], t[2]-t[0]), w.normal) > 0 else t[::-1]])
    for w in (east, north):
        for k in range(int(w.length/1.0)):
            lozenge(w, .5+k, FRIEZE+.5, .48)
    for r in range(5):
        for k in range(3):
            lozenge(east, .65+k*1.1+(r % 2)*.3, .7+r*.95, .5)


def top(m, far):
    """The machines under a roof of solar panels, on posts, with a pale screen round them."""
    box = lambda x0, x1, y0, y1: s.Polygon([at(x0, y0), at(x0, y1), at(x1, y1), at(x1, y0)])
    y = 61-SEA
    slab(m, "pale", box(21, 46.5, 7, 27.6), y, 64.0-SEA, "roof")
    slab(m, "solar", box(20, 44.5, 9.4, 28.4), 65.3-SEA, 65.9-SEA, under="solar")
    # Without a gap between, so that nobody falls onto the machines.
    slab(m, "glass" if not far else "solar", box(22, 43, 11, 26.8), 64.0-SEA, 65.3-SEA)
    if far:
        return
    for i in range(1, 8):
        w = wall(m, at(20, 9.4 + i*2.4), at(44.5, 9.4 + i*2.4))
        w.box("roof", .3, w.length-.3, 65.9-SEA, 65.96-SEA, -.06, .06)
    for i in range(1, 6):
        w = wall(m, at(20 + i*4.1, 9.4), at(20 + i*4.1, 28.4))
        w.box("roof", .3, w.length-.3, 65.9-SEA, 65.96-SEA, -.06, .06)
    bushes(m, [(4.6, y_) for y_ in range(7, 26, 3)], 53-SEA, 1)
    bushes(m, [(x, 33.6) for x in (5, 7.5, 10, 12.5)], 49.2-SEA, 2)
    bushes(m, [(x, 38) for x in (18, 20.5, 23)], 45.3-SEA, 3)
    bushes(m, [(14, y_) for y_ in (8, 11, 14, 24, 26.5)], 57-SEA, 4)


def build(far=False):
    m = Model(MATERIALS)
    shops(m, far)
    tower(m, far)
    top(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "ilona-rose-house.glb")
    build(True).save(here / "ilona-rose-house-far.glb")
