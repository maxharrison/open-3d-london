"""The large shop at the east end of Oxford Street, built as a corner house of tea rooms: a front of white glazed stone with
tall windows, columns, a curved pediment and an iron balcony, and plain brick behind. OSM way/425013593 and its parts, from
E529745 N181403, give the plan. The 1 m survey gives the roofs, from 37 m to 51 m above the sea, with the ground at 26 m.
The photo of June 2022 from St Giles Circus shows the east 12 m of the front. The edges of the houses beside it, with their
places from OSM, give the widths in it. The heights in it are scaled to the roof of the house on the right in the survey.
Not in any photo, so guessed: the rest of the front, which repeats these 12 m, everything above the second cornice, and the
walls to the other streets. The names and the banner are left out."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"stone": (0xE2DBCB, 0, .55), "brick": (0xC9AE95, 0, .9), "glass": (0x6B7880, .4, .12), "sash": (0x4C5054, .2, .5),
             "iron": (0x3E4043, .3, .5), "roof": (0x8E8D8A, 0, .9), "slate": (0x55585D, 0, .8)}
E0, N0, SEA = 529745, 181403, 25.96
p = lambda e, n: (529000 + e - E0, 181000 + n - N0)
FOOT = -4
RING = [(713.1, 374.87), (741.36, 378.76), (762.94, 381.16), (778.19, 381.6), (775.94, 393.92), (779.88, 394.97), (777.09, 408.35),
        (775.44, 416.64), (785.71, 419.09), (795.97, 421.54), (791.59, 435.98), (791.27, 436.55), (782.2, 432.72), (781.94, 433.28),
        (778.58, 440.8), (769.13, 436.12), (769.31, 434.89), (760.24, 433.05), (760.15, 433.82), (751.16, 431.96), (751.42, 431.25),
        (745.54, 429.92), (738.23, 426.38), (725.69, 420.24), (706.07, 411.13), (710.21, 393.93)]
OUT = s.Polygon([p(*q) for q in RING])
STREET = -.85                                      # The pavement of Oxford Street
# Heights over that pavement, from the photo.
SHOP, SILL, HEAD, UP, UPHEAD, CORNICE, TOPS, CROWN, ATTIC, RIDGE = 5.0, 6.3, 9.6, 11.9, 13.2, 14.0, 14.7, 16.3, 19.2, 22.4


def slab(m, name, shape, y0, y1, top):
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .3:
            m.prism(name, list(s.geometry.polygon.orient(part).exterior.coords)[:-1], y0, y1, top)


def zone(*corners):
    return s.Polygon([p(*q) for q in corners]).intersection(OUT)


def front(m, a, b):
    """A piece of the front. s runs from a to b, h starts at the pavement of Oxford Street."""
    class Street(Front):
        def at(self, s_, h, d):
            return super().at(s_, h + STREET, d)

        def map(self, sh, d):
            return super().map(np.asarray(sh, float) + [0, STREET], d)
    t = (np.array(b) - a)/np.linalg.norm(np.array(b)-a)
    return Street(m, a, b, np.array(a) + np.array([-t[1], t[0]])*5)


def opening(w, c, half, h0, h1, far, cols=2, rows=5, deep=.3, sill=True):
    """A window in a plain frame that stands a little out of the wall."""
    hole = w.opening(c, half, h0, h1)
    if far:
        w.relief("glass", hole, .02, .06, "none")
        return hole
    w.reveal("stone", hole, -deep, 0)
    w.window(hole, -deep, cols, rows, .07, .09)
    w.surround("stone", hole, .28, 0, .1, False)
    if sill:
        w.box("stone", c-half-.35, c+half+.35, h0-.28, h0-.02, 0, .26, (4,))
    return hole


def house(w, left, right, far, columns=True):
    """A pavilion of 17.8 m: end piers with a window, a narrow window, and a tall one between columns under a curved pediment."""
    L = right-left
    f = lambda x: left + x*L/17.8
    holes = []
    for x, half, r in ((2.15, .95, 0), (5.45, .75, 0), (8.9, 1.45, 1), (12.35, .75, 0), (15.65, .95, 0)):
        holes.append(opening(w, f(x), half, SILL, HEAD, far, 3 if r else 2, 5, .55 if r else .4))
        holes.append(opening(w, f(x), min(half, 1.0), UP, UPHEAD, far, 3, 2))
    if far:
        w.box("stone", f(6.4), f(11.4), HEAD+.3, HEAD+1.5, 0, .6, (4,))
        return holes
    for x in (6.95, 10.85):
        w.column("stone", f(x), SHOP+.75, HEAD+.35, .36, .45)
    w.box("stone", f(6.3), f(11.5), HEAD+.35, HEAD+.75, 0, .8, (4,))
    w.pediment("stone", f(6.2), f(11.6), HEAD+.8, 1.15, .02, .75, arc=True)
    for k in range(5):                              # The carved head in the pediment
        w.bump("stone", f(8.9)+(-.5, .5, 0, -.3, .3)[k], HEAD+(1.1, 1.1, 1.35, .55, .55)[k], .38, .55, .3)
    for x in (4.05, 13.75):                         # The edges of the end piers
        w.box("stone", f(x)-.32, f(x)+.32, SHOP+.7, CORNICE-.1, 0, .16, (4,))
    for x in (.3, 17.5):
        w.box("stone", f(x)-.26, f(x)+.26, SHOP+.7, CORNICE-.1, 0, .16, (4,))
    for x in (6.95, 10.85):                         # Hanging garlands over the columns
        w.box("stone", f(x)-.2, f(x)+.2, UP-.1, CORNICE-.2, 0, .14, (4,))
    # The iron balcony on the lower cornice.
    a, b = f(1.2), f(16.6)
    for h in (TOPS+.12, TOPS+1.0):
        w.box("iron", a, b, h-.05, h+.05, .75, .85)
    n = round((b-a)/.5)
    for k in range(n+1):
        c = a + (b-a)*k/n
        w.box("iron", c-.05, c+.05, TOPS, TOPS+1.15, .75, .85, (0,))
    for x in (2.6, 6.95, 10.85, 15.2):
        ring = s.Point(f(x), TOPS+.75).buffer(.7, quad_segs=3)
        w.relief("iron", ring.difference(ring.buffer(-.22)), .86, .96, "all")
    return holes


def middle(w, left, right, far):
    """Bays of 4.2 m with flat columns between them. A guess."""
    n = max(1, round((right-left)/4.2))
    holes = []
    for k in range(n):
        c = left + (k+.5)*(right-left)/n
        holes += [opening(w, c, 1.2, SILL, HEAD, far, 3, 5), opening(w, c, .95, UP, UPHEAD, far, 3, 2)]
    if not far:
        for k in range(n+1):
            c = np.clip(left + k*(right-left)/n, left+.4, right-.4)
            w.pilaster("stone", c-.4, c+.4, SHOP+.75, CORNICE-.1, .16)
    return holes


def oxford_street(m, far):
    west = front(m, p(713.1, 374.87), p(741.36, 378.76))
    centre = front(m, p(741.36, 378.76), p(760.4, 380.88))
    east = front(m, p(760.4, 380.88), p(778.19, 381.6))
    for w, parts in ((west, ((house, 0, 17.8), (middle, 17.8, west.length))), (centre, ((middle, 0, centre.length),)),
                     (east, ((house, 0, east.length),))):
        L = w.length
        holes = []
        for make, a, b in parts:
            holes += make(w, a, b, far)
        # Shops: a wide opening in each bay under a plain band, and stone piers between.
        n = max(1, round(L/4.45))
        shops = [s.box(L*k/n+.5, .5, L*(k+1)/n-.5, SHOP-1.15) for k in range(n)]
        face = s.box(0, FOOT-STREET, L, ATTIC)
        # Small windows behind the balcony.
        small = [s.box(L*(k+.5)/n-.75, TOPS+.35, L*(k+.5)/n+.75, CROWN-.45) for k in range(n)]
        if far:
            w.relief("stone", face, -.8, .03, "none")
            for q in shops:
                w.relief("glass", q, .04, .06, "none")
            for q in small:
                w.relief("glass", q, .04, .06, "none")
        else:
            w.relief("stone", face.difference(s.union_all([*holes, *shops, *small])), -.6, 0, "none")
            for q in shops:
                w.reveal("stone", q, -.7, 0)
                w.window(q, -.7, 3, 1, .08, .12, split=2.9)
            for q in small:
                w.reveal("stone", q, -.4, 0)
                w.window(q, -.4, 3, 1, .07, .08)
            for k in range(n+1):
                c = np.clip(L*k/n, .42, L-.42)
                w.box("stone", c-.42, c+.42, FOOT-STREET, SHOP-.9, 0, .14, (0, 4))
                w.box("stone", c-.5, c+.5, SHOP-1.05, SHOP-.8, 0, .2, (4,))
        if far:
            for lo, hi, d in ((SHOP+.1, SHOP+.7, .45), (CORNICE, TOPS, .9), (CROWN, CROWN+.75, .75), (ATTIC-.3, ATTIC, .25)):
                w.box("stone", 0, L, lo, hi, 0, d, (4,))
        else:
            w.cornice("stone", 0, L, SHOP+.1, SHOP+.75, .5)
            w.cornice("stone", 0, L, CORNICE, TOPS, .9)
            w.cornice("stone", 0, L, CROWN, CROWN+.8, .8)
            w.row("stone", 0, L, .8, .3, CROWN+.02, CROWN+.35, 0, .6)
            w.row("stone", 0, L, .6, .28, CORNICE-.02, CORNICE+.18, 0, .35)
            w.box("stone", 0, L, ATTIC-.3, ATTIC, 0, .25, (4,))
            for k in range(n):
                c = L*(k+.5)/n
                q = s.box(c-.8, CROWN+1.2, c+.8, ATTIC-.6)
                w.relief("glass", q, .01, .02, "none")
                w.surround("stone", q, .18, 0, .1, False)


def bricks(m, far):
    """Plain windows on the walls to Hanway Street and Hanway Place. A guess."""
    walls = [(k, a, b) for k, (a, b) in enumerate(zip(RING, RING[1:] + RING[:1])) if k in (9, 11, 14, 16, 18, 20, 21, 22, 23)]
    high = {9: 14, 11: 12, 14: 12, 16: 15, 18: 7, 20: 15, 21: 15, 22: 10, 23: 10}
    for k, a, b in walls:
        a, b = np.array(p(*a)), np.array(p(*b))
        L = np.linalg.norm(b-a)
        if L < 3:
            continue
        t = (b-a)/L
        w = Front(m, a, b, a + np.array([-t[1], t[0]])*5)
        n = max(1, round(L/3.4))
        for j in range(n):
            c = L*(j+.5)/n
            for h in np.arange(4.2, high[k]-1.5, 3.6):
                q = s.box(c-.7, h, c+.7, h+2)
                w.relief("glass", q, .02, .03, "none")
                if not far:
                    w.surround("stone", q, .14, 0, .08)
        w.box("stone", 0, L, 3.2, 3.5, 0, .12, (4,))
        w.box("stone", 0, L, high[k]-.5, high[k]-.25, 0, .15, (4,))


def build(far=False):
    m = Model(MATERIALS)
    inner = OUT.difference(s.LineString([p(713.1, 374.87), p(741.36, 378.76), p(760.4, 380.88), p(778.19, 381.6)]).buffer(.75, cap_style="flat"))
    cut = lambda shape: shape.intersection(inner)
    # Roofs from the survey, as heights above the sea.
    front_ = cut(zone((700, 365), (790, 365), (790, 386), (738, 386), (705, 383)))
    parts = [("brick", front_, SEA+STREET+ATTIC, "slate"),
             ("brick", cut(zone((705, 383), (738, 386), (738, 401), (700, 393))), 46.1, "roof"),
             ("brick", cut(zone((700, 393), (738, 401), (738, 414), (722, 407), (700, 402))), 42.0, "roof"),
             ("brick", cut(zone((700, 402), (722, 407), (738, 414), (738.2, 428), (700, 412))), 37.0, "roof"),
             ("brick", cut(zone((738, 386), (756, 386), (756, 397), (738, 397))), 45.0, "roof"),
             ("brick", cut(zone((756, 386), (774, 386), (773, 399), (756, 397))), 48.6, "roof"),
             ("brick", cut(zone((738, 397), (756, 397), (773, 399), (768, 424), (738, 422))), 47.6, "roof"),
             ("brick", cut(zone((738, 422), (768, 424), (768, 437), (738, 437))), 45.0, "slate"),
             ("brick", cut(zone((774, 386), (790, 386), (790, 419.5), (769, 414), (773, 399))), 44.0, "roof"),
             ("brick", cut(zone((769, 414), (775, 416), (774, 427), (768, 427))), 40.5, "roof"),
             ("brick", cut(zone((775, 415), (784.5, 418), (783, 427), (774, 427))), 34.4, "roof"),
             ("brick", cut(zone((768, 427), (783, 427), (781.9, 433.3), (778.6, 441), (768, 437))), 39.7, "roof"),
             ("brick", cut(zone((784.5, 415), (797, 421), (792, 438), (782, 433), (783, 427))), 41.6, "roof")]
    for name, shape, z, top in parts:
        slab(m, name, shape, FOOT, z-SEA, top)
    slab(m, "slate", front_.buffer(-1.3, join_style="mitre"), STREET+ATTIC-.5, 48.4-SEA, "slate")
    # Stair tower, lift houses and machines on the roof.
    for e, n, x, y, lo, hi in ((767, 390.5, 4.5, 6.5, 48, 51.1), (744.5, 417, 6, 5, 47, 50.3), (742.5, 409, 5, 6, 47, 49.8), (746.5, 398, 6, 8, 44.5, 50.4),
                               (760, 404, 7, 8, 47, 50.7), (756.5, 414, 5, 6, 47, 50.2), (727, 383.6, 9, 3.5, 47, 49.4)):
        slab(m, "roof" if e != 767 else "stone", s.box(*p(e-x/2, n-y/2), *p(e+x/2, n+y/2)), lo-SEA, hi-SEA, "roof")
    oxford_street(m, far)
    # The white end wall over the low house in the east.
    end = front(m, p(778.19, 381.6), p(775.94, 393.92))
    end.box("stone", 0, end.length, FOOT-STREET, ATTIC, -.5, .02, (0,))
    if not far:
        ring = s.box(.9, 10.4, 5.6, 15.6)
        end.relief("stone", ring.buffer(.25, join_style="mitre").difference(ring), .02, .12)
    party = front(m, p(710.21, 393.93), p(713.1, 374.87))
    party.box("brick", 0, party.length, FOOT-STREET, ATTIC, -.5, .02, (0,))
    bricks(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "oxford-street-primark.glb")
    build(True).save(here / "oxford-street-primark-far.glb")
