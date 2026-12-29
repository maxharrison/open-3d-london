"""Two Soho Place, the glass block with the theatre @sohoplace. OSM way/1136764100 and its parts, from E529815 N181272, give
the plan. The 1 m survey gives the roofs: 48 m above the sea for the front on Charing Cross Road, 52.4 m in the south, 56.9 m
for the garden in the west, 61.7 m for the block and 65.5 m for the screen round its machines, with the ground at 25 m. The
photo of the front gives the steel columns, the panes and the hanging stair, and the photo from the air of July 2026 gives
the fronts in the south and the west and the terraces. Two bays north of the stair and the front to the new street are a
guess. The screen on the stair stays blank."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model, Wall

MATERIALS = {"steel": (0xB4AEA6, .75, .25), "glass": (0x5F8088, .5, .1), "fin": (0xC5CCCB, .1, .6), "clad": (0x8B8D8E, .1, .7),
             "dark": (0x3C3E43, .2, .5), "roof": (0xA9A8A4, 0, .9), "plant": (0x5C7040, 0, 1), "screen": (0xD9DBDB, 0, .6)}
E0, N0 = 529815, 181272
p = lambda e, n: (529000 + e - E0, 181000 + n - N0)
FOOT = -4
LOW, SOUTH, GARDEN, TOP, PLANT = 23.1, 27.5, 32.0, 36.8, 40.8
NW, N1, NE = p(797.16, 282.59), p(816, 290.79), p(825.84, 295.07)
SE, S1, SW, W1, W2 = p(835.57, 259.1), p(824.21, 254.17), p(807.28, 246.82), p(797.35, 269.42), p(801.95, 271.43)
OUT = [NW, W2, W1, SW, S1, SE, NE]
BLOCK = [p(798.19, 280.01), p(808.99, 255.41), p(829.27, 264.27), p(818.47, 288.87)]
WEST = [W2, W1, p(804.39, 253.4), p(808.99, 255.41)]
STAIR = [p(833.73, 266.34), p(837.02, 267.82), p(836.08, 271.53), p(832.72, 270.1)]


def v(q, h):
    return np.array([q[0], h, -q[1]])


def flat(m, name, shape, h, down=False):
    for part in s.get_parts(shape):
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = [v(q, h) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
            m.add(name, [c[::-1] if down else c])


def slab(m, name, ring, y0, y1, top=None, under=None):
    shape = ring if isinstance(ring, s.Geometry) else s.Polygon(ring)
    for part in s.get_parts(shape):
        m.prism(name, list(s.geometry.polygon.orient(part).exterior.coords)[:-1], y0, y1, top)
    if under:
        flat(m, under, shape, y0, True)


def grow(ring, d):
    return s.Polygon(ring).buffer(d, join_style="mitre")


def wall(m, a, b):
    """A wall with the inside on its left, for a line that runs round the building anticlockwise."""
    t = np.array(b) - a
    return Wall(m, a, b, np.array(a) + t/2 + np.array([-t[1], t[0]]))


def panes(w, a, b, lo, hi, far, floor=3.9, pitch=1.5, name="fin", out=.16, band=.35):
    """A front of glass with a pale band at each floor and upright fins."""
    n = max(1, round((hi-lo)/floor))
    for k in range(n+1):
        h = lo + (hi-lo)*k/n
        w.box(name, a, b, max(lo, h-band/2), min(hi, h+band/2), -.3, -.02, (3, 4, 5) if far else (4,))
    n = max(1, round((b-a)/(pitch*4 if far else pitch)))
    for k in range(n+1):
        c = np.clip(a + (b-a)*k/n, a+.06, b-.06)
        w.box(name, c-.06, c+.06, lo, hi, -.3, out, (0, 1, 4))


def front(m, far):
    """The front on Charing Cross Road: six steel columns, a blank ribbon over the ground floor, and tall panes."""
    w = wall(m, SE, NE)
    L = w.length
    at = [.35, 6.6, 12.5, 18.6, 24.7, 30.8, L-.35]
    w.box("dark", 0, L, 4.8, 5.5, -.6, .05, (4,))
    w.box("fin", 0, L, LOW-.5, LOW+.15, -.6, .05, (4,))
    w.box("glass", at[4], L, .4, 4.8, -.6, -.45, (0, 1, 4))
    w.box("dark", 0, at[4], FOOT, 4.8, -.6, -.3, (0, 1, 4))
    for c in at:
        w.box("steel", c-.28, c+.28, FOOT, LOW+.5, -.6, .4, (0, 4))
    if far:
        for h in (9.2, 12.9):
            w.box("dark", 0, L, h-.15, h+.15, -.5, -.3, (3, 4, 5))
        return
    for i, (a, b) in enumerate(zip(at, at[1:])):
        for h in (8.75, 9.55, 12.45, 13.25):
            w.box("dark", a, b, h-.06, h+.06, -.5, -.38, (3, 4, 5))
        for h in (7.0, 10.8, 14.6, 16.6, 19.4):
            w.box("dark", a, b, h-.05, h+.05, -.5, -.36, (3, 4, 5))
        for k in (1, 2):
            c = a + (b-a)*k/3
            w.box("dark", c-.05, c+.05, .4 if i > 3 else 5.5, LOW-.5, -.5, -.34, (0, 1, 4))
        for k in range(5):
            c = a + (b-a)*(k+.5)/5
            w.box("dark", c-.04, c+.04, 14.6, 19.4, -.45, -.3, (4,))
        if i < 4:                                       # Frames for bills on the dark wall of the theatre
            for k in range(3):
                c = a + (b-a)*(k+.5)/3
                w.box("glass", c-.5, c+.5, 1, 2.9, -.3, -.22, (4,))


def stair(m, far):
    """A glass box with a stair, which hangs over the pavement. Its north side is a tall screen."""
    lo, hi = 5.0, 23.8
    slab(m, "glass", STAIR, lo, hi, "roof", "dark")
    ring = STAIR
    side = [wall(m, a, b) for a, b in zip(ring, ring[1:] + ring[:1])]
    side[2].box("screen", .15, side[2].length-.1, lo+.3, hi-.2, -.1, .12, (4,))
    if far:
        return
    for w in side[:2]:
        for h in (lo+.15, 8.7, 12.4, 16.1, 19.8, hi-.12):
            w.box("fin", 0, w.length, h-.08, h+.08, -.1, .06, (4,))
        for c in (.06, w.length-.06):
            w.box("dark", c-.06, c+.06, lo, hi, -.1, .08, (4,))
    # The flights behind the glass, drawn on it.
    w = side[1]
    for k in range(5):
        a, b = (.3, w.length-.3) if k % 2 else (w.length-.3, .3)
        h = lo + .8 + k*3.6
        w.beam("clad", (a, h), (b, h+3), .16, .06, .03)


def build(far=False):
    m = Model(MATERIALS)
    core = grow(OUT, -.55)
    slab(m, "dark", core, FOOT, 5)
    slab(m, "glass", core, 5, LOW, "roof")
    south = s.Polygon([p(808.99, 255.41), p(804.39, 253.4), SW, S1, p(821.3, 260.79)])
    slab(m, "glass", south.buffer(-.3, join_style="mitre"), LOW, SOUTH, "roof")
    slab(m, "glass", grow(WEST, -.3), LOW, GARDEN, "roof")
    slab(m, "glass", grow(BLOCK, -.3), LOW, TOP-.4)
    slab(m, "fin", grow(BLOCK, .02), TOP-.4, TOP, "roof", "fin")
    front(m, far)
    stair(m, far)
    # The block that stands back, on all four sides.
    b = BLOCK
    for a, c, lo in ((b[1], b[2], SOUTH), (b[2], b[3], LOW), (b[3], b[0], LOW)):
        w = wall(m, a, c)
        panes(w, 0, w.length, lo, TOP-.4, far)
    w = wall(m, b[0], b[1])
    panes(w, 0, 9.35, LOW, TOP-.4, far)
    panes(w, 9.35, w.length, GARDEN, TOP-.4, far)
    # The west front: grey cladding below, a pale panel with a slit in the north, and glass in the south.
    for a, c in ((NW, W2), (W2, W1)):
        q = wall(m, a, c)
        q.box("clad", 0, q.length, FOOT, LOW, -.6, 0, (0,))
    w = wall(m, W1, SW)
    L = w.length
    cut = 17.4                                          # Where the stair core in the corner begins
    w.box("clad", 0, L, FOOT, 19.2, -.6, 0, (0, 4))
    w.box("clad", 0, 4.6, 19.2, GARDEN, -.6, 0, (0, 4))
    w.box("glass", 1.9, 3.1, 20, GARDEN-1, 0, .06, (4,))
    panes(w, 4.6, cut, 19.2, GARDEN, far, 4.2)
    if not far:
        for h in (6.4, 12.8):
            w.box("dark", 0, L, h-.04, h+.04, -.01, .03, (4,))
        w.box("dark", 1.6, 4.2, 14.6, 17.6, 0, .05, (4,))
        w.box("dark", 15.6, 18.4, FOOT, 4.6, 0, .05, (4,))
    q = wall(m, W2, W1)
    q.box("clad", 0, q.length, LOW, GARDEN, -.4, 0, (0, 4))
    # The core in the south-west corner is a grey tower, open at the top.
    c = np.array(SW)
    t, o = (np.array(S1)-SW), (np.array(W1)-SW)
    t, o = t/np.linalg.norm(t), o/np.linalg.norm(o)
    corner = [tuple(c + t*x + o*y) for x, y in ((0, 0), (5.6, 0), (5.6, 6.6), (0, 6.6))]
    slab(m, "clad", corner, FOOT, 28.6, "roof")
    if not far:
        inner = [tuple(c + t*x + o*y) for x, y in ((1, 1), (4.6, 1), (4.6, 5.6), (1, 5.6))]
        slab(m, "dark", inner, 28.6, 28.62)
        for k in range(6):
            q = wall(m, corner[0], corner[1])
            q.box("dark", 0, 5.6, 3.6+k*4.2, 3.7+k*4.2, -.01, .04, (4,))
    # The south front.
    w = wall(m, SW, S1)
    w.box("clad", 5.6, w.length, FOOT, 14.6, -.6, 0, (0, 4))
    panes(w, 5.6, w.length, 14.6, SOUTH, far, 4.2)
    w = wall(m, S1, SE)
    w.box("clad", 0, w.length, FOOT, 14.6, -.6, 0, (0, 4))
    panes(w, 0, w.length, 14.6, LOW, far, 4.2)
    # The front to the new street, with the canopy over the doors of the theatre.
    w = wall(m, NE, NW)
    panes(w, 0, w.length, 5.4, LOW, far, 3.9, 2)
    w.box("dark", 0, w.length, 4.7, 5.4, -.6, .03, (4,))
    slab(m, "steel", [p(805.73, 288.76), p(806.63, 286.72), p(816, 290.79), p(815.04, 292.9)], 4.1, 4.6, under="steel")
    if not far:
        w.box("glass", 11, 20.6, .1, 4, -.5, -.3, (0, 4))
        for k in range(7):
            w.box("steel", 11+k*1.6-.05, 11+k*1.6+.05, .1, 4, -.4, -.24, (0, 1, 4))
    # The screen round the machines on the roof.
    ring = grow([p(799.8, 278.6), p(809.2, 257.8), p(825.3, 265.0), p(816.3, 285.6)], 0)
    slab(m, "clad", ring, TOP, PLANT-1.6 if not far else PLANT, "roof")
    if not far:
        r = np.asarray(s.geometry.polygon.orient(ring).exterior.coords)
        for a, c in zip(r, r[1:]):
            w = wall(m, tuple(a), tuple(c))
            w.box("clad", 0, w.length, PLANT-1.6, PLANT, -.25, 0, (0,))
            for k in range(1, round(w.length/3)):
                x = w.length*k/round(w.length/3)
                w.box("dark", x-.04, x+.04, TOP, PLANT, -.01, .03, (4,))
        for e, n, x, z in ((806, 272, 3, 4), (811, 268, 4, 3), (815, 275, 5, 3), (812, 279, 3, 3), (818, 270, 3, 4)):
            c = np.array(p(e, n))
            slab(m, "fin", [tuple(c + t*i*x/2 + o*j*z/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], PLANT-1.6, PLANT-.5)
        # Plants on the terraces.
        rnd = np.random.default_rng(3)
        for a, c, h, n in ((p(799.6, 268.8), p(805.6, 255), GARDEN, 9), (p(812, 252), p(823.4, 256.8), SOUTH, 6), (p(829.4, 277), p(832.4, 266), LOW, 5)):
            for k in range(n):
                q = np.array(a) + (np.array(c)-a)*(k+.5)/n + rnd.uniform(-.4, .4, 2)
                r, g = rnd.uniform(.7, 1.1), rnd.uniform(.9, 2.6)
                low = [tuple(q + r*np.array([np.cos(u), np.sin(u)])) for u in np.linspace(0, 2*np.pi, 7)[:-1]]
                tip = v(q, h + g)
                for x, y in zip(low, low[1:] + low[:1]):
                    m.add("plant", [[v(x, h), v(y, h), v(y, h+g*.6)], [v(x, h), v(y, h+g*.6), v(x, h+g*.6)], [v(x, h+g*.6), v(y, h+g*.6), tip]])
    for a, c, h in ((W1, p(804.39, 253.4), GARDEN), (p(812.6, 249.2), S1, SOUTH)):
        w = wall(m, a, c)
        w.box("glass", .2, w.length-.2, h, h+1.1, -.5, -.42)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "two-soho-place.glb")
    build(True).save(here / "two-soho-place-far.glb")
