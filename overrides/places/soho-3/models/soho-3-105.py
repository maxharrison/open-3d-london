from big_r2 import *

Block.keep = ("green", "in", "lit")

B, S, K, P = "brick", "stone", "iron", "stone:pier"
h = Big("105", {B: (0x874734, 0, .9), S: (0xddd8cd, 0, .8), K: (0x1e2022, .2, .5), P: (0x75635b, 0, .8), "green": (0x2f3d33, 0, .6), "sash": (0xf0eee8, 0, .6),
                "red": (0xa03028, 0, .6), "lit": (0x3f9a55, 0, .5), "lamp": (0xffc060, 0, .4), "wood": (0x6a3f2a, 0, .7)}, 17.2, [0, 1])
TOP, E = 17.2, 8.9
f1, f2, f3 = (5.5, 7.9), (9.5, 11.4), (12.8, 14.4)


def corner_face(x0, x1, cols, pil, quoin, holes):
    """The building on the corner, on both of its streets."""
    f = h.f
    half = .5
    ws = [R(c - half, lo, c + half, hi) for c in cols for lo, hi in (f1, f2, f3)]
    h.face(B, 4.0, TOP - .4, [w for w in ws if w.bounds[1] < 9], 0, x0, x1)
    for w in ws:
        a, lo, b, hi = w.bounds
        if lo > 9:                                     # flat above the first floor
            h.flat(S, a - .28, b + .28, lo - .1, hi + .25, .07)
            h.flat("glass", a, b, lo, hi, .08)
            h.flat("sash", a, b, (lo + hi) / 2 - .04, (lo + hi) / 2 + .04, .09)
            if lo == f2[0]:
                f.box(S, a - .4, b + .4, hi + .25, hi + .4, 0, .2, (3, 4, 5))
                f.relief(S, s.Polygon([(a - .4, hi + .4), (b + .4, hi + .4), ((a + b) / 2, hi + .7)]), .18, .18, "none")
            continue
        h.pane(w, S, 1, 2, -.18, t=.07)
        f.relief(S, R(a - .28, lo - .1, b + .28, hi + .25).difference(w), .07, .07, "none")
        if lo == f2[0]:
            f.box(S, a - .4, b + .4, hi + .25, hi + .4, 0, .2, (4,))
            f.relief(S, s.Polygon([(a - .4, hi + .4), (b + .4, hi + .4), ((a + b) / 2, hi + .7)]), .18, .18, "none")
        elif lo == f1[0]:
            f.box(S, a - .35, b + .35, hi + .25, hi + .4, 0, .15, (4,))
        else:
            f.box(S, a - .12, a + .12 + 1, hi + .25, hi + .38, 0, .12, (4,))
    for a, b in pil:
        f.box(S, a, b, 5.0, 8.4, 0, .12, (4,))
    for a, b in quoin:
        f.box(S, a, b, 5.0, TOP - 1.9, 0, .09, (4,))
        for k in range(3):
            h.flat(P, a, b, 10.4 + k * 1.9, 10.46 + k * 1.9, .095)
    trim(x0, x1)
    n = max(2, round((x1 - x0) / 1.5))
    for k in range(n):
        c = x0 + (k + .5) * (x1 - x0) / n
        f.box(S, c - .12, c + .12, TOP - 1.6, TOP - .95, .1, .45, (0, 1, 3, 4))


def trim(x0, x1):
    f = h.f
    f.box("green", x0, x1, 3.95, 4.7, 0, .1, (4,))
    f.box(S, x0, x1, 4.7, 5.0, 0, .22, (4,))
    f.box(S, x0, x1, 8.5, 9.1, 0, .25, (4,))
    f.box(S, x0, x1, 12.3, 12.42, 0, .1, (4,))
    f.box(S, x0, x1, TOP - 1.9, TOP - .9, 0, .12, (4,))
    f.box(S, x0, x1, TOP - .95, TOP, -.45, .6)


def pier(a, b, foot=.7):
    f = h.f
    f.box(P, a, b, 0, 3.55, 0, .1, (0, 1, 4))
    f.box(S, a - .06, b + .06, 3.5, 3.95, 0, .16, (1, 4))


def dormer(c):
    f = h.f
    f.box(S, c - .6, c + .6, TOP, TOP + 1.2, -1.2, 0, (0, 1, 4))
    o = f.opening(c, .3, TOP + .15, TOP + .95, True, 2)
    f.relief("glass", o, .02, .02, "none")
    f.gable(S, c - .8, c + .8, TOP + 1.15, .5, -1.2, .12)


def pedwin(c, lo, hi, half=.52, ped=True, deep=.25):
    f = h.f
    w = R(c - half, lo, c + half, hi)
    if not ped:
        h.flat(S, c - half - deep, c + half + deep, lo - .1, hi + .22, .07)
        h.flat("glass", c - half, c + half, lo, hi, .08)
        h.flat("sash", c - .035, c + .035, lo, hi, .09)
        h.flat("sash", c - half, c + half, lo + (hi - lo) * .72, lo + (hi - lo) * .72 + .08, .09)
        return w
    h.pane(w, S, 2, 1, -.18, t=.07)
    h.flat("sash", c - half, c + half, lo + (hi - lo) * .72, lo + (hi - lo) * .72 + .08, -.15)
    f.relief(S, R(c - half - deep, lo - .1, c + half + deep, hi + .22).difference(w), .07, .07, "none")
    if ped:
        f.box(S, c - .95, c + .95, hi + .22, hi + .34, 0, .18, (4,))
        f.relief(S, s.Polygon([(c - .95, hi + .34), (c + .95, hi + .34), (c, hi + .84)]), .17, .17, "none")
        f.relief(B, s.Polygon([(c - .55, hi + .42), (c + .55, hi + .42), (c, hi + .7)]), .18, .18, "none")
    return w


# Shaftesbury Avenue
f, W = h.use(0).f, h.W
cols = (1.95, 4.5, 7.05)
glz = [R(.75, .8, 2.4, 3.5), R(3.3, .8, 5.0, 3.5), R(5.9, .8, 7.9, 3.5)]
h.face(P, DEEP, 4.0, glz, 0, 0, E)
corner_face(0, E, cols, ((0, .65), (2.9, 3.55), (5.45, 6.1), (8.15, 8.8)), ((0, .6), (8.2, 8.85)), [])
for c in cols:
    dormer(c)
h.room(.75, 7.9, 3.5)
for w in glz:
    h.pane(w, P, 2, 1, -.25, "red", glass="clear", t=.1)
    a, _, b, _ = w.bounds
    h.flat(K, a, b, .05, .5, .015)
for a, b in ((0, .7), (2.45, 3.25), (5.05, 5.85), (7.95, E)):
    pier(a, b)
h.lights(1, 7.6, 2.9, -1, 3)
f.box("wood", 1.2, 7.4, 0, 1.05, -2.3, -1.8, (0, 3, 4, 5))
# the long range beside it
g1, g2 = (5.55, 7.3), (9.4, 11.0)
XS = (10.8, 13.4, 16.1, 19.7, 23.6, 28.6)
arches = [f.opening(c, .78, .05, 3.55, True, 6) for c in (10.8, 13.4, 16.1)]
wine2 = f.opening(19.7, 1.35, .05, 3.6, True, 6)
chat = f.opening(23.6, 1.0, .05, 3.7, True, 6)
side = R(27.6, .05, 29.1, 2.9)
ws = [R(c - .52, lo, c + .52, hi) for c in XS for lo, hi in (g1, g2)]
h.face(S, DEEP, 4.3, arches, 0, E, 17.9)
h.face(S, DEEP, 3.1, [x.intersection(R(0, -9, 99, 3.1)) for x in (wine2, chat)] + [side], 0, 17.9, W)
h.face(B, 3.1, 4.3, [x.intersection(R(0, 3.1, 99, 9)) for x in (wine2, chat)], 0, 17.9, W)
h.face(B, 4.3, 11.9, [w for w in ws if w.bounds[1] < 9], 0, E, W)
for c in XS:
    pedwin(c, *g1)
    pedwin(c, *g2, ped=False)
for y, t, out in ((8.05, .12, .1), (8.85, .14, .12), (4.25, .2, .2)):
    f.box(S, E, W, y, y + t, 0, out, (4,))
f.box(S, E, W, 11.5, 12.0, 0, .3, (4,))
f.box(S, E, W, 12.0, 12.75, -.45, .08)
for c in (9.35, 12.1, 14.75, 17.5, 21.6, 25.6, 30.6):
    f.box(B, c - .3, c + .3, 4.5, 11.3, 0, .09, (4,))
    for y in (7.75, 11.1):
        f.box(S, c - .36, c + .36, y, y + .35, 0, .18, (3, 4, 5))
for c in (17.95, 22.0, 26.2):
    f.box(S, c - .06, c + .06, 3.2, 11.5, .05, .16, (1, 4))
# balcony with balusters
f.box(S, E, 17.8, 4.4, 4.6, 0, .26, (4,))
f.box(S, E, 17.8, 5.3, 5.45, .1, .27, (4,))
for k in range(13):
    x = E + .35 + k * .7
    f.box(S, x - .07, x + .07, 4.6, 5.3, .12, .22, (0, 1, 3, 4, 5))
for c in (19.7, 23.6):
    f.box(S, c - .8, c + .8, 5.25, 5.4, .02, .25, (4,))
    for k in range(3):
        f.box(S, c - .5 + k * .5 - .07, c - .5 + k * .5 + .07, 4.45, 5.25, .08, .2, (0, 1, 4))
f.box(S, 27.1, 30.1, 4.5, 5.45, 0, .26, (4,))
# the arches
for o in arches + [chat]:
    x0, _, x1, y1 = o.bounds
    f.relief(S, o.buffer(.2).difference(o).intersection(R(0, 2.6, 99, 9)).simplify(.03), .1, .1, "none")
    h.room(x0, x1, y1, 2)
    h.pane(o, K, 2, 1, -.35, K, glass="clear", t=.08)
    h.flat(K, x0, x1, 2.6, 2.72, -.31)
for c in (9.4, 12.1, 14.75, 17.4):
    f.box(S, c - .5, c + .5, 2.5, 2.75, 0, .12, (4,))
for a, b in ((E, 9.9), (11.7, 12.5), (14.3, 15.2), (17.0, 18.3), (21.1, 22.5), (24.7, 27.5), (29.2, W)):
    h.flat(K, a, b, -.3, .75, .015)
x0, _, x1, y1 = wine2.bounds
h.room(x0, x1, y1, 2.6)
f.reveal(S, wine2, -.35, 0)
for c, r in ((16.1, .95), (19.7, 1.5)):                # the round black blinds
    o = f.opening(c, r, 2.35, 2.35 + 1.45, True, 6) if r > 1.2 else f.opening(c, r, 2.4, 3.75, True, 6)
    f.relief(K, o, 0, .25, "all")
    h.word("FOOD&WINE", c, 2.5, .3 if r > 1.2 else .22, .25, "lit", r * 1.85)
h.goods(18.5, 20.9, (.8, 1.5), ("red", "lamp", "lit", "sash"), 6, size=.35)
h.goods(22.9, 24.3, (1.1, 1.7), ("red", "lamp", "sash"), 4, -1.8)
h.pane(side, S, 1, 1, -.3, K, glass="wood", rim=True)
f.gable(S, 21.0, 22.4, 2.75, .45, 0, .12)
# the open loggia under its gable, and the dormers
L0, L1 = 11.3, 15.5
o = [f.opening(c, .72, 12.9, 14.75, True, 6) for c in (12.55, 14.25)]
f.relief(S, R(L0, 12.0, L1, 15.5).difference(s.union_all(o)), -.3, .25, "all")
h.flat(K, L0 + .1, L1 - .1, 12.8, 15, -.3)
f.box(S, L0 - .2, L1 + .2, 15.4, 15.75, -2.2, .42)
f.box(S, L0 - .1, L1 + .1, 12.75, 12.9, 0, .5, (4,))
h.flat(S, L0, L1, 13.4, 13.5, .27)
f.box(S, 12.2, 14.6, 15.75, 16.4, -2, .15, (4,))
f.gable(S, 11.9, 14.9, 16.4, 1.7, -2, .2)
f.relief(B, s.Polygon([(12.7, 16.6), (14.1, 16.6), (13.4, 17.5)]), .22, .22, "none")
for c, half in ((19.7, .75), (23.6, .75), (28.6, .95)):
    f.box(S, c - half - .1, c + half + .1, 12.3, 15.4, -1.8, .1, (0, 4))
    h.pane(R(c - .5, 13.0, c + .5, 14.8), None, 2, 2, .12, rim=True)
    f.box(S, c - half - .25, c + half + .25, 15.2, 15.45, -1.8, .25)
    f.gable(S, c - half - .1, c + half + .1, 15.45, 1.1, -1.8, .2)

# Great Windmill Street
f, W = h.use(1).f, h.W
cols = (1.9, 4.5, 7.5, 10.7, 13.5, 16.5)
glz = [R(11.5, .9, 13.1, 3.5), R(13.7, .9, 15.1, 3.5), R(15.7, .9, 17.4, 3.5)]
h.face(P, DEEP, 4.0, glz, 0, 0, W)
corner_face(0, W, cols, ((0, .7), (2.95, 3.5), (5.6, 6.5), (8.7, 9.5), (11.8, 12.4), (14.7, 15.4), (17.6, W)), ((0, .7), (8.7, 9.5), (17.7, W)), [])
for c in cols:
    dormer(c)
h.room(11.5, 17.4, 3.5)
for w in glz:
    h.pane(w, P, 2, 1, -.25, "red", glass="clear", t=.1)
for a, b in ((.0, .8), (2.3, 2.8), (5.5, 6.4), (8.5, 9.4), (10.0, 10.5), (11.0, 11.45), (13.15, 13.65), (15.15, 15.65), (17.45, W)):
    pier(a, b)
for a, b, name, n in ((.8, 2.3, K, 1), (2.8, 5.5, "wood", 2), (6.4, 8.5, P, 2), (9.4, 10.0, P, 1), (10.5, 11.0, P, 1)):
    h.pane(R(a, .05 if n and a < 6 else .8, b, 3.5), None, n, 1, .02, K, glass="glass" if name == P else name, t=.07)
for k in range(4):
    h.flat(K, 2.9, 5.4, 2.5 + k * .24, 2.58 + k * .24, .035)
h.lights(11.8, 17.2, 2.9, -1, 3)
f.box("wood", 12, 17, 0, 1.05, -2.2, -1.7, (0, 3, 4, 5))
# the round corner between the two streets
ring = [(529593.38, 180764.63), (529595.28, 180764.08), (529596.54, 180763.93), (529598.16, 180764.71)]
for k, (a, b) in enumerate(zip(ring, ring[1:])):
    f = h.extra(a, b)
    L = f.length
    h.flat(S, 0, L, 4.9, TOP, .01)
    for j in range(3):
        h.flat(P, 0, L, 10.4 + j * 1.9, 10.46 + j * 1.9, .016)
    trim(0, L)
    h.flat(P, 0, L, -.3, 4, .01)
    f.box(S, 0, L, 3.5, 3.95, 0, .12, (4,))
    if k == 1:
        for lo, hi in (f1, f2, f3):
            h.pane(R(L / 2 - .4, lo, L / 2 + .4, hi), None, 1, 2, .03, rim=True)
            f.relief(S, R(L / 2 - .6, lo - .1, L / 2 + .6, hi + .2).difference(R(L / 2 - .4, lo, L / 2 + .4, hi)), .02, .02, "none")
E1 = h.zone(0, -20, E, 9, -40)
h.mass(3.9, [(E1.union(h.near(1, 9)), TOP - .1, B, "slate"), (h.near(0, 1.3), 12.3, B, "slate"), (h.near(0, 6), 15.6, "slate", "slate"), (None, 18.5, "slate", "slate")], B)
f = h.use(0).f
f.box(B, 21.2, 22.2, 15, 17.6, -2.6, -2)
h.save()
