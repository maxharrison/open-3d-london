"""One Soho Place, the dark office block over the ticket hall of the Tube. OSM way/1147371744 and its parts, from E529790
N181330, give the plan. The 1 m survey gives the roofs: 46.1 m above the sea for the strip on Oxford Street, 50.2 m for the
wedge in the south and the east, 62.3 m for the main block and 66.3 m for the storey that stands back, with the ground at
25.1 m. The photo from Oxford Street of August 2022, with a fitted camera, gives floors of 4 m, bays of about 5.6 m, the
order of glass, ledge and band in each floor, and the entrance of the Tube below a glass box. The photo from the air of
July 2026 gives the pale bands of the wedge and what stands on the roof.
Not in any photo, so guessed: the shop fronts in the south and the west, and the wall to the mews.
The entrance of the Tube is a recess of 3 m. The blue band over it has no letters."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model, Wall

MATERIALS = {"metal": (0x4C4D52, .25, .5), "cream": (0xCFC3AC, 0, .8), "glass": (0x4B6A74, .5, .1), "mesh": (0x75777C, .2, .6),
             "steel": (0x9A9793, .3, .5), "blue": (0x34406F, 0, .6), "roof": (0xA9A8A4, 0, .9), "rust": (0x92705F, .1, .8)}
E0, N0 = 529790, 181330
p = lambda e, n: (529000 + e - E0, 181000 + n - N0)
FOOT, FLOOR = -4, 4.0
SHOP, STRIP, WEDGE, MAIN, UPPER = 9.1, 21.1, 25.1, 37.1, 41.2      # The floors where each part begins or ends
SOFFIT = 4.1                                                       # Over the entrance of the Tube
OUT = [p(*q) for q in ((754.13, 361.03), (754.83, 355.82), (756.48, 343.28), (761.59, 344.27), (778.86, 304.04), (782.04, 296.63),
       (782.86, 294.88), (784.25, 294.31), (785.17, 294.61), (821.55, 310.56), (822.65, 311.36), (822.57, 312.92),
       (813.58, 352.59), (812.68, 358.51), (808.48, 362.04), (804.3, 365.56), (799.3, 365.3), (772.76, 363.78))]
TOWER = [p(*q) for q in ((754.83, 355.82), (756.48, 343.28), (761.59, 344.27), (778.86, 304.04), (780.58, 302.85), (782.21, 302.77),
         (813.36, 308.03), (815.2, 309.38), (815.7, 311.34), (813.06, 352.53), (812.68, 358.51), (808.48, 362.04), (804.3, 365.56))]
BACK = [p(*q) for q in ((780.5, 306.6), (809.9, 311.6), (808.6, 344), (808.4, 359.2), (804.8, 362.0), (789, 359.5), (781.8, 357.8), (784.4, 346), (776, 336.5), (774, 329.5))]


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


def walls(m, line):
    """The walls along a line of points that runs round the building anticlockwise."""
    out = []
    for a, b in zip(line, line[1:]):
        t = np.array(b) - a
        out.append(Wall(m, a, b, np.array(a) + t/2 + np.array([-t[1], t[0]])))
    return out


def storey(w, base, band, far, first=False):
    """One floor: a band, a ledge above it, and glass that stands back. Bays have a pierced panel at both ends."""
    L = w.length
    w.box(band, 0, L, base+.05, base+.9, -.55, -.04, (3, 4, 5) if far else (4,))
    if far:
        return
    w.box("metal", 0, L, base+1.12, base+1.24, -.5, .22, (4,))
    w.box("metal", 0, L, base+3.35, base+FLOOR+.05, -.55, -.38, (1, 4))
    n = max(1, round(L/5.6))
    if L < 2.4:
        return
    for k in range(n):
        x0, x1 = L*k/n, L*(k+1)/n
        for a, b in ((x0+.2, x0+.95), (x1-.95, x1-.2)):
            w.box("mesh", a, b, base+1.24, base+3.35, -.5, -.42, (0, 1, 4))
        c = (x0+x1)/2
        w.box("metal", c-.05, c+.05, base+.9, base+3.35, -.5, -.4, (0, 1, 4))


def posts(w, lo, hi, far, wide=.3, out=.06):
    """The upright bars between the bays."""
    L = w.length
    n = max(1, round(L/(11.2 if far else 5.6)))
    if L < 2.4:
        return
    for k in range(n+1):
        c = np.clip(L*k/n, wide/2, L-wide/2)
        w.box("metal", c-wide/2, c+wide/2, lo, hi, -.5, out, (0, 1, 4) if far else (0, 4))


def rail(m, line, y, far, high=1.1, name="metal"):
    """The edge of a terrace: a low band, posts and a rail with a gap between."""
    for w in walls(m, line):
        L = w.length
        if far:
            w.box(name, 0, L, y, y+high*.75, -.2, 0, (0, 3, 5))
            continue
        w.box(name, 0, L, y, y+.3, -.3, 0)
        w.box(name, 0, L, y+high-.2, y+high, -.2, 0)
        for k in range(max(1, round(L/2.8))+1):
            c = np.clip(L*k/max(1, round(L/2.8)), .1, L-.1)
            w.box(name, c-.08, c+.08, y+.3, y+high-.2, -.18, -.02, (0, 1))


def louvres(w, far):
    """The floor of the machines above the shops, with two bands of slats."""
    L = w.length
    w.box("mesh", 0, L, SHOP, SHOP+FLOOR, -.55, -.2, (3, 4, 5) if far else (4,))
    if far:
        return
    for h in (0, 1.95, 3.85):
        w.box("metal", 0, L, SHOP+h, SHOP+h+.18, -.5, .1, (4,))
    for h in (.65, 1.2, 2.6, 3.2):
        w.box("metal", 0, L, SHOP+h, SHOP+h+.14, -.3, -.1, (4,))


def body(m, far):
    strip = s.Polygon([p(754.13, 361.03), p(754.83, 355.82), p(799.3, 364.55), p(799.3, 365.3), p(772.76, 363.78)])
    low = s.Polygon(OUT).difference(strip.buffer(.01))
    core = low.buffer(-.55, join_style="mitre").buffer(0)
    slab(m, "glass", core, SHOP, WEDGE, "cream", "metal")
    slab(m, "glass", grow(TOWER, -.55), WEDGE, MAIN, "cream")
    slab(m, "glass", s.Polygon([p(754.9, 360.5), p(755.4, 355.4), p(798.8, 363.9), p(798.8, 364.7), p(772.8, 363.2)]), SHOP, STRIP, "cream", "metal")
    P = lambda *q: [p(*x) for x in q]
    north = P((804.3, 365.56), (799.3, 364.55))
    behind = P((799.3, 364.55), (754.83, 355.82))
    splay = P((812.68, 358.51), (808.48, 362.04), (804.3, 365.56))
    east_low = P((813.58, 352.59), (812.68, 358.51))
    east = P((815.7, 311.34), (813.06, 352.53))
    south = P((780.58, 302.85), (782.21, 302.77), (813.36, 308.03), (815.2, 309.38), (815.7, 311.34))
    mews = P((761.59, 344.27), (778.86, 304.04))
    corner = P((778.86, 304.04), (780.58, 302.85))
    party = P((754.13, 361.03), (754.83, 355.82), (756.48, 343.28), (761.59, 344.27))
    wedge = P((778.86, 304.04), (782.04, 296.63), (782.86, 294.88), (784.25, 294.31), (785.17, 294.61), (821.55, 310.56), (822.65, 311.36),
              (822.57, 312.92), (813.58, 352.59))
    front = P((799.3, 365.3), (772.76, 363.78), (754.13, 361.03))
    high = [WEDGE + FLOOR*k for k in range(3)]
    for line, floors, band in ((north, [13.1, 17.1, 21.1, *high], "metal"), (splay, [13.1, 17.1, 21.1, *high], "metal"),
                               (east_low, [13.1, 17.1, 21.1, *high], "metal"), (behind, [21.1, *high], "metal"), (east, high, "metal"),
                               (south, high, "metal"), (corner, high, "metal"), (mews, [13.1, 17.1, 21.1, *high], "metal"),
                               (wedge, [13.1, 17.1, 21.1], "cream"), (front, [13.1, 17.1], "cream")):
        for w in walls(m, line):
            for base in floors:
                storey(w, base, band, far)
            posts(w, floors[0], floors[-1]+FLOOR, far)
    for w in walls(m, party):
        w.box("metal", 0, w.length, FOOT, MAIN if w.a[1] < 27 else STRIP, -.56, -.05, (0, 1))
    for line in (north, splay, east_low, wedge, front):
        for w in walls(m, line):
            louvres(w, far)
    for w in walls(m, mews):
        louvres(w, far)
    for w in walls(m, P((799.3, 364.4), (799.3, 365.3))):
        w.box("metal", 0, w.length, SHOP, STRIP+1.9, -.5, 0)
    # The top edges.
    edge = P((754.83, 355.82), (756.48, 343.28), (761.59, 344.27), (778.86, 304.04), (780.58, 302.85), (782.21, 302.77), (813.36, 308.03),
             (815.2, 309.38), (815.7, 311.34), (813.06, 352.53), (812.68, 358.51), (808.48, 362.04), (804.3, 365.56), (754.83, 355.82))
    rail(m, edge, MAIN, far, 1.6)
    rail(m, wedge, WEDGE, far)
    rail(m, front, STRIP, far, 1.9)


def shops(m, far):
    """The two floors behind the pavement, with the recess of the Tube at the corner of Oxford Street."""
    ring = s.Polygon(OUT).buffer(-.6, join_style="mitre")
    a, b, c, d = p(796.6, 365.15), p(804.3, 365.56), p(808.48, 362.04), p(811.4, 359.6)
    mouth = s.LineString([a, b, c, d]).buffer(3, cap_style="flat", join_style="mitre")
    slab(m, "steel", ring.difference(mouth), FOOT, SOFFIT)
    slab(m, "glass", ring, SOFFIT, SHOP, None, "steel")
    walls_, tube = [walls(m, [x, y])[0] for x, y in zip(OUT, OUT[1:] + OUT[:1])], 4.4
    for i, w in enumerate(walls_):
        L = w.length
        if i < 3:                                       # Party walls
            continue
        if i == 3:                                      # The wall to the mews
            w.box("metal", 0, L, FOOT, SHOP, -.62, -.1, (0, 1, 4))
            continue
        w.box("metal", 0, L, SHOP-.35, SHOP+.02, -.62, -.02, (3, 4, 5) if far else (4,))
        if 12 <= i <= 16:                               # The glass box over the entrance, with a blank blue band
            hi = tube if i == 16 else L
            w.box("blue", 0, hi, SOFFIT+.1, SOFFIT+.8, -.62, .06)
            w.box("steel", 0, hi, SOFFIT-.02, SOFFIT+.1, -.62, .02)
            if i != 16:
                continue
        x = tube if i == 16 else 0
        if L < 2.4:
            w.box("metal", 0, L, FOOT, SOFFIT+.8, -.62, -.12, (0, 1, 4))
            continue
        w.box("metal", x, L, SOFFIT+.2, SOFFIT+.8, -.62, -.08, (3, 4, 5) if far else (4,))
        w.box("glass", x, L, .5, SOFFIT+.2, -.62, -.5, (0, 1, 4))
        n = max(1, round((L-x)/(11 if far else 5.6)))
        for k in range(n+1):
            q = np.clip(x + (L-x)*k/n, x+.22, L-.22)
            w.box("metal", q-.22, q+.22, FOOT, SHOP, -.62, .02, (0, 1, 4))
            for g in (() if far or k == n else (1/3, 2/3)):
                h = q + g*(L-x)/n
                w.box("metal", h-.05, h+.05, .5, SHOP, -.6, -.42, (0, 1, 4))
    # The round column at the corner, and dark gates at the back of the recess.
    col = np.array(p(803.6, 364.0))
    slab(m, "steel", [tuple(col + .62*np.array([np.cos(t), np.sin(t)])) for t in np.linspace(0, 2*np.pi, 7 if far else 17)[:-1]], FOOT, SOFFIT)
    for h in () if far else (1.05, 2.0):
        slab(m, "blue", [tuple(col + .66*np.array([np.cos(t), np.sin(t)])) for t in np.linspace(0, 2*np.pi, 17)[:-1]], h, h+.22, "blue", "blue")
    back = list(s.Polygon(OUT).buffer(-3.02, join_style="mitre").exterior.coords)
    for x, y in zip(back, back[1:]):
        t = np.array(y) - x
        if np.linalg.norm(t) > 2 and s.LineString([x, y]).distance(s.LineString([a, b, c, d])) < 3.1:
            w = Wall(m, x, y, np.mean(OUT, axis=0))
            part = s.LineString([x, y]).intersection(s.LineString([a, b, c, d]).buffer(3.1, cap_style="flat"))
            if part.is_empty:
                continue
            f = sorted(s.LineString([x, y]).project(s.Point(q)) for q in part.coords)
            if f[1] - f[0] > 1 and not far:
                w.box("metal", f[0]+.2, f[1]-.2, .2, SOFFIT-.5, -.2, .06, (4,))


def roof(m, far):
    y = MAIN
    slab(m, "glass", BACK, y, UPPER-.9, None)
    slab(m, "metal", grow(BACK, .35), UPPER-.9, UPPER+.35, "roof", "metal")
    if not far:
        ring = np.asarray(s.geometry.polygon.orient(s.Polygon(BACK)).exterior.coords)
        for a, b in zip(ring, ring[1:]):
            for w in walls(m, [a, b]):
                n = max(1, round(w.length/2.8))
                for k in range(n):
                    w.box("metal", w.length*k/n-.06, w.length*k/n+.06, y, UPPER-.9, -.05, .1, (0, 1, 4))
                w.box("metal", 0, w.length, y+.0, y+.35, -.05, .1, (0, 4))
    # The pavilion under a rusty roof, and the lift tower beside it.
    top = [p(789.2, 346.8), p(797.6, 323.2), p(806.9, 326.6), p(800.8, 352.5)]
    slab(m, "glass", grow(top, -1), UPPER, 44.2)
    slab(m, "rust", top, 44.2, 44.7, under="metal")
    slab(m, "metal", [p(789.6, 335.5), p(793.0, 324.6), p(797.0, 325.8), p(793.4, 337.0)], UPPER, 43.8, "roof")
    if not far:
        for e, n in ((793.5, 344), (798.5, 346), (797, 339), (800.5, 337), (802.5, 341), (801, 331.5), (804, 330.5)):
            c = np.array(p(e, n))
            slab(m, "metal", [tuple(c + .9*np.array([np.cos(t), np.sin(t)])) for t in np.linspace(0, 2*np.pi, 9)[:-1]], 44.7, 44.95)
        for a, b in ((784, 312), (788, 312.6), (793, 313.5)):
            slab(m, "metal", [p(a, b), p(a+3, b+.5), p(a+2.6, b+3.4), p(a-.4, b+2.9)], UPPER+.35, UPPER+.7)
    # Pale machines on the terrace in the west.
    for e, n, x, z, h in ((766.5, 347, 4, 3, 2.6), (771, 341, 5, 3, 1.8), (766.5, 336, 3, 4, 2.2), (772.5, 335, 2.5, 2.5, 1.5), (780.3, 324, 6, 4.5, 3)):
        c = np.array(p(e, n))
        t = np.array([.92, .39])
        o = np.array([-.39, .92])
        base = MAIN if e < 779 else UPPER+.3
        slab(m, "roof", [tuple(c + t*i*x/2 + o*j*z/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], base, base + h*(1 if e < 779 else .5))


def build(far=False):
    m = Model(MATERIALS)
    shops(m, far)
    body(m, far)
    roof(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "one-soho-place.glb")
    build(True).save(here / "one-soho-place-far.glb")
