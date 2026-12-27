"""100 Bishopsgate. OSM way/665615923 and its parts, from E533218 N181385, give a parallelogram at the foot and a rectangle
above 95 m. Between them, one sloping plane of glass in the north and one in the south turn the first into the second.
The 1 m survey, taken while it was being built, gives the top: a screen at 172.5 m, a walk at 168 m behind it and the plant
rooms. It also shows the tower 58 to 60 m long, and OSM has 54 to 56 m. A camera fitted to photo 06 from Tower Bridge finds
60 m. So above the lobby the model is 4 m longer than OSM, to the south east.
Photos 03 and 04 give the storeys, 3.95 m each with one tall one, and the height of the folds, 96.6 m. Photo 00 gives
the frames of the south side, photo 02 those of the west side, photos 01 and 03 the smooth glass in the north.
No photo shows the lobby finished, or the east side below the roof. Their details are a guess."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

MATERIALS = {"glass": (0x7E9CB8, 0, .08), "glass:dark": (0x4E636D, 0, .08), "glass:pale": (0xA3B8C8, 0, .08),
             "metal": (0xB0B4B5, .15, .45), "band": (0xC4C7C6, .1, .45), "dark": (0x343A3F, .1, .6), "roof": (0x84888A, 0, .9)}
FLOOR, FIRST, SOFFIT = 3.95, 8.5, 7.4
TALL = 6                                       # The sixth storey is a third taller, for the plant
LEVELS = [FIRST + FLOOR*(k + (.3 if k >= TALL else 0)) for k in range(39)]     # Up to 162.8 m
FOLD = LEVELS[22]                              # 96.6 m
CROWN, TOP, WALK = LEVELS[38] + 3.1, 172.5, 168
DEEP = -4

# Corners. S and N are the acute ones at the foot, W is the corner in Bishopsgate that stays upright.
W, S, S1 = np.array([-10.65, 33.03]), np.array([-40.78, -9.38]), np.array([-33.04, 1.16])
T, N = np.array([9.89, -31.92]), np.array([41.9, 9.47])
EAST = np.array([.792, -.6105])                # The way along the two long sides of the rectangle
LONGER = 4
T1 = T + EAST*LONGER
N1 = np.array([33.7, -1.13]) + EAST*LONGER
OUT = np.array([.6105, .792])                  # The way out of the north side
RUN = (N - W) @ OUT                            # 13.4 m, how far the foot stands out in the north
N2 = N1 + OUT*RUN                              # The foot of the east side
GROUND = [(-43, -10, 1.2), (-23, 18, .9), (-7, 33, 1), (16, 23, .7), (39, 12, .2), (21, -19, -.4), (-12, -24, -.4),
          (-35, -13, .1)]                      # The map's ground, less the 14.43 m where the model stands


class Plane(Front):
    """A wall from a to b with the building on the left hand. It leans in by lean metres for each metre of height.
    A wall with frames lies back by their depth, so that they end at the outline."""
    def __init__(self, m, a, b, lean=0, deep=0):
        a, b = np.array(a, float), np.array(b, float)
        self.deep = deep
        super().__init__(m, a, b, (a+b)/2 + [a[1]-b[1], b[0]-a[0]])
        self.back = -lean*self.normal

    def at(self, s_, h, d):
        return super().at(s_, h, d-self.deep) + self.back*h

    def map(self, sh, d):
        p = super().map(sh, d-self.deep)
        return p + p[..., 1:2]*self.back

    def along_(self, p):
        """How far along the wall a point of the plan is."""
        return float((np.asarray(p) - self.a) @ self.along)


def flat(f, name, shape, d):
    f.relief(name, shape, d, d, "none")


def rect(f, name, a, b, lo, hi, d):
    flat(f, name, s.box(a, lo, b, hi), d)


def spans(shape, line):
    """The pieces of a line inside a shape, as (start, end) along its longer axis."""
    out = []
    for p in s.get_parts(shape.intersection(s.LineString(line))):
        if p.geom_type == "LineString" and p.length > .3:
            c = np.array(p.coords)
            out.append((c.min(0), c.max(0)))
    return out


def uprights(f, name, shape, xs, wide, d0, d1, lo=0):
    for x in xs:
        for (x0, h0), (_, h1) in spans(shape, [(x, -9), (x, 300)]):
            if d0 is None:
                rect(f, name, x-wide/2, x+wide/2, max(lo, h0), h1, d1)
            else:
                f.box(name, x-wide/2, x+wide/2, max(lo, h0), h1, d0, d1, (0, 1, 4))


def ledges(f, name, shape, zs, tall, d0, d1, up=0):
    for z in zs:
        for (x0, _), (x1, _) in spans(shape, [(-99, z+up), (199, z+up)]):
            if d0 is None:
                rect(f, name, x0, x1, z+up-tall/2, z+up+tall/2, d1)
            else:
                f.box(name, x0, x1, z+up-tall/2, z+up+tall/2, d0, d1, (3, 4, 5))


def rows(lo, hi):
    return [z for z in LEVELS if lo - .1 < z < hi - .3]


def comb(w, pitch):
    n = round(w/pitch)
    return np.linspace(.12, w-.12, n+1)


def framed(f, shape, far, rng, deep, pitch=1.5):
    """The west, south and east sides: a frame round every pane, with a double ledge on each floor."""
    flat(f, "glass", shape, 0)
    x0, h0, x1, h1 = shape.bounds
    zs = rows(h0, h1)
    if far:
        ledges(f, "metal", shape, zs, .85, None, .12)
        uprights(f, "metal", shape, comb(x1, 3)[1:-1], .55 if deep > .4 else .35, None, .16, FIRST)
        return
    for z in zs:                               # Blinds
        for x in np.arange(x0+.8, x1-1, pitch):
            if rng.random() < .05 and shape.contains(s.box(x, z+.5, x+pitch, z+3.4)):
                rect(f, "glass:pale", x, x+pitch, z+rng.choice([.5, 1.4, 2.2]), z+3.4, .02)
    ledges(f, "dark", shape, zs, .5, None, .05)
    for up in (-.32, .32):
        ledges(f, "band", shape, zs, .16, 0, deep, up)
    uprights(f, "metal", shape, comb(x1, pitch), .15, 0, deep-.04, FIRST)


def smooth(f, shape, far, pitch=1.5):
    """The sloping plane in the north and the wall above it: flush panes with fine dark joints."""
    flat(f, "glass:pale", shape, 0)
    x0, h0, x1, h1 = shape.bounds
    ledges(f, "band", shape, rows(h0, h1), .5 if far else .28, None, .04, .15)
    if not far:
        ledges(f, "dark", shape, rows(h0, h1), .13, None, .04, -.07)
        uprights(f, "dark", shape, comb(x1, pitch)[1:-1], .05, None, .05, FIRST)


def banded(f, shape, far, rng, pitch=1.5):
    """The upright triangles at the foot: dark glass and one white ledge on each floor, as in photo 03."""
    flat(f, "glass:dark", shape, 0)
    x0, h0, x1, h1 = shape.bounds
    zs = rows(h0, h1)
    ledges(f, "band", shape, zs, .7 if far else .42, None if far else 0, .12, 0)
    if not far:
        ledges(f, "dark", shape, zs, .55, None, .05, -.5)
        uprights(f, "dark", shape, comb(x1, pitch)[1:-1], .06, None, .05, FIRST)
        for z in zs:
            for x in np.arange(x0+.6, x1-1, pitch):
                if rng.random() < .1 and shape.contains(s.box(x, z+.5, x+pitch, z+2.2)):
                    rect(f, "glass", x+.05, x+pitch-.05, z+.3, z+rng.choice([1.6, 3]), .03)


def edge(f, p, q, name="band", wide=.35, d=.3):
    """A metal strip on the wall from p to q, inside of the line on its left."""
    p, q = np.array(p, float), np.array(q, float)
    n = np.array([p[1]-q[1], q[0]-p[0]])/np.linalg.norm(q-p)*wide
    f.relief(name, s.Polygon([p, q, q+n, p+n]), 0, d)


def sheet(m, name, shape, y, down=False):
    for t in s.get_parts(s.constrained_delaunay_triangles(shape if hasattr(shape, "area") else s.Polygon(shape))):
        c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        t = np.array([(x, y, -n) for x, n in c])
        m.add(name, [t[::-1] if down else t])


def plan(z):
    """The outline at a height below the fold."""
    k = z/FOLD
    ends = [(W, W), (S, S1), (S, T1), (T1, T1), (N2, N1), (N, W)]
    return [a + (b-a)*k for a, b in ends]


def ground(p):
    d = [(1/(.5 + np.hypot(p[0]-x, p[1]-y))**2, z) for x, y, z in GROUND]
    return sum(w*z for w, z in d) / sum(w for w, _ in d)


def sides(m, far, rng):
    top = lambda f, *p: [(f.along_(q), z) for q, z in p]
    # West, with the deep frames of photo 02
    f = Plane(m, W, S, deep=.5)
    a, b, c = f.along_(S), f.along_(S1), 1.1
    k = lambda z: a + (b-a)*z/FOLD             # The leaning edge in the south
    face = s.Polygon([(0, SOFFIT), (k(SOFFIT), SOFFIT), (b, FOLD), (b, TOP), (0, TOP)])
    pane = s.Polygon([(c, FIRST), (k(FIRST)-.5, FIRST), (b-.5, FOLD), (b-.5, CROWN), (c, CROWN)])
    flat(f, "metal", face, -.02)
    framed(f, pane, far, rng, .5)
    edge(f, (.02, SOFFIT), (.02, TOP), "band", -.3, .55)
    edge(f, (k(SOFFIT), SOFFIT), (b, FOLD), "band", .4, .55)
    edge(f, (b, FOLD), (b, TOP), "band", .4, .55)
    crown(m, f, c, b-.5, far)

    # South: the leaning plane, and the upright triangle to the east of it
    f = Plane(m, S1 - OUT*RUN, T1 - OUT*RUN, RUN/FOLD, .35)
    x = f.along_(S)
    low = lambda z: x + (f.length-x)*z/FOLD
    flat(f, "glass:pale", s.Polygon([(x*(1-SOFFIT/FOLD), SOFFIT), (low(SOFFIT), SOFFIT), (f.length, FOLD), (0, FOLD)]), -.02)
    framed(f, s.Polygon([(1.9, FIRST+7), (low(FIRST+7), FIRST+7), (f.length, FOLD), (1.9, FOLD)]), far, rng, .35)
    if not far:                                # The strip of plain glass beside the west side
        edge(f, (1.9, FIRST+3), (1.9, FOLD), "band", .25, .35)
    edge(f, (low(SOFFIT), SOFFIT), (f.length, FOLD), "band", .3, .3)
    f = Plane(m, S, T1)
    w = f.length
    banded(f, s.Polygon([(w*SOFFIT/FOLD, SOFFIT), (w, SOFFIT), (w, FOLD)]), far, rng)
    fascia(f, w*FIRST/FOLD, w)
    f = Plane(m, S1, T1, deep=.35)
    flat(f, "glass:pale", s.box(0, FOLD, f.length, TOP), -.02)
    framed(f, s.box(1.9, FOLD, f.length-.3, CROWN), far, rng, .35)
    if not far:
        edge(f, (1.9, FOLD), (1.9, TOP), "band", .25, .35)
    crown(m, f, 1.9, f.length-.3, far)

    # East, frames again. Its foot stands behind the lower building beside it.
    f = Plane(m, T1, N2, deep=.35)
    a, b = f.length, f.along_(N1)
    k = lambda z: a + (b-a)*z/FOLD
    flat(f, "metal", s.Polygon([(0, SOFFIT), (k(SOFFIT), SOFFIT), (b, FOLD), (b, TOP), (0, TOP)]), -.02)
    framed(f, s.Polygon([(.5, FIRST), (k(FIRST)-.5, FIRST), (b-.5, FOLD), (b-.5, CROWN), (.5, CROWN)]), far, rng, .35)
    edge(f, (.02, SOFFIT), (.02, TOP), "band", -.3, .4)
    edge(f, (k(SOFFIT), SOFFIT), (b, FOLD), "band", .3, .4)
    edge(f, (b, FOLD), (b, TOP), "band", .3, .4)
    crown(m, f, .5, b-.5, far)

    # North: smooth glass that leans in, and the dark triangle that ends in a point at the corner of Bishopsgate
    f = Plane(m, N2, W + OUT*RUN, RUN/FOLD)
    x = f.along_(N)
    k = lambda z: x + (f.length-x)*z/FOLD
    smooth(f, s.Polygon([(0, SOFFIT), (k(SOFFIT), SOFFIT), (f.length, FOLD), (0, FOLD)]), far)
    f = Plane(m, N, W)
    w = f.length
    banded(f, s.Polygon([(w*SOFFIT/FOLD, SOFFIT), (w, SOFFIT), (w, FOLD)]), far, rng)
    fascia(f, w*FIRST/FOLD, w)
    edge(f, (w-.02, SOFFIT), (w-.02, FOLD), "metal", .8, .14)
    f = Plane(m, N1, W)
    smooth(f, s.box(0, FOLD, f.length, TOP), far)
    rect(f, "dark", 0, f.length, FOLD-.1, FOLD+.1, .05)
    edge(f, (f.length-.02, FOLD), (f.length-.02, TOP), "metal", .8, .14)


def fascia(f, a, b):
    rect(f, "metal", a, b, SOFFIT, FIRST, .1)


def crown(m, f, a, b, far):
    """The screen round the plant rooms: tall open fins, as in photos 02 and 04."""
    rect(f, "metal", a, b, CROWN, TOP, 0)
    n = round((b-a)/(3 if far else 1.5))
    for k in range(n):
        x0, x1 = a + (b-a)*k/n, a + (b-a)*(k+1)/n
        rect(f, "roof", x0+(.7 if far else .3), x1-(.7 if far else .3), CROWN+.5, TOP-.6, .04)
        if not far:
            f.box("metal", x0-.1, x0+.1, CROWN, TOP, 0, .45, (0, 4))
    f.box("band", a, b, CROWN-.2, CROWN+.2, 0, .5, (3, 4, 5)) if not far else None


def top(m, far):
    ring = [W, S1, T1, N1]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        f = Plane(m, b, a)                     # The back of the screen
        x = f.length
        rect(f, "metal", .5, x-.5, WALK, TOP, .5)
    p = s.geometry.polygon.orient(s.Polygon(ring))
    sheet(m, "band", p.difference(p.buffer(-.5, join_style="mitre")), TOP)
    sheet(m, "roof", p, WALK)
    at = lambda u, v: W - OUT*v + EAST*u       # From the west corner, along and across
    box = lambda u0, v0, u1, v1: [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)]
    m.prism("metal", box(4, 4, 55, 35), WALK, 172, "roof")
    if far:
        return
    for u in np.arange(8, 52, 6):              # Coolers and hatches on the plant rooms. A guess.
        m.prism("metal", box(u, 9, u+4, 13), 172, 172.45, "dark")
        m.prism("metal", box(u, 25, u+4, 29), 172, 172.45, "dark")


def foot(m, far):
    """The lobby stands back behind the columns that photo 03 shows. The glass and the doors are a guess."""
    under = s.Polygon(plan(SOFFIT))
    sheet(m, "metal", under, SOFFIT, True)
    base = s.geometry.polygon.orient(s.Polygon([W, S, T, N])).buffer(-3.6, join_style="bevel")
    ring = np.asarray(s.geometry.polygon.orient(base).exterior.coords)
    for a, b in zip(ring[:-1], ring[1:]):
        f = Plane(m, a, b)
        w = f.length
        if w < .5:
            continue
        rect(f, "glass", 0, w, DEEP, SOFFIT, 0)
        if far:
            continue
        g = max(ground(a), ground(b)) + .2
        f.box("dark", 0, w, DEEP, g, -.1, .12, (0, 3, 4, 5))
        for x in comb(w, 3):
            f.box("metal", x-.07, x+.07, g, SOFFIT, 0, .22, (0, 1, 4))
        f.box("metal", 0, w, g+2.9, g+3.1, 0, .16, (3, 4, 5))
        if w > 30:
            for c in (w*.36, w*.64):
                doors(f, c, min(ground(a), ground(b)))
    n = 5 if far else 14
    turn = np.arange(n)*2*np.pi/n
    inner = s.Polygon([W, S, T, N]).buffer(-1.3, join_style="mitre")
    ring = np.asarray(s.geometry.polygon.orient(inner).exterior.coords)
    for a, b in zip(ring[:-1], ring[1:]):
        w = np.linalg.norm(b-a)
        k = round(w/9)
        for i in range(k):
            x, y = a + (b-a)*i/k
            if under.buffer(-.6).contains(s.Point(x, y)):
                m.prism("band", [(x+.55*np.cos(t), y+.55*np.sin(t)) for t in turn], DEEP, SOFFIT)


def doors(f, x, y):
    f.box("metal", x-3, x+3, y+3, y+3.3, 0, 1.6)
    for k in (-3, -.12, 2.75):
        f.box("metal", x+k, x+k+.25, y-.6, y+3, 0, .5, (0, 1, 4))
    for k in (-1.45, 1.45):
        rect(f, "glass:pale", x+k-1.3, x+k+1.3, y-.6, y+3, .26)
        f.box("dark", x+k-.06, x+k+.06, y-.6, y+3, .26, .34, (0, 1, 4))


def build(name, far):
    m, rng = Model(MATERIALS), np.random.default_rng(100)
    sides(m, far, rng)
    top(m, far)
    foot(m, far)
    m.save(Path(__file__).with_name(name))


build("100-bishopsgate.glb", False)
build("100-bishopsgate-far.glb", True)
