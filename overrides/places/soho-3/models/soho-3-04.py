from big_r1 import *

P, B, D, K, S = "stucco", "stucco:brown", "sash:dark", "sash:black", "stone"
h = Big("04", BASE | {P: (0xe2dfcf, 0, .85), B: (0x7d635c, 0, .85), D: (0x46363a, 0, .7), K: (0x1e2224, 0, .5), S: (0xc4bdb0, 0, .85),
                      "sash:red": (0xe02a20, 0, .4), "lamp": (0xffb060, 0, .4)},
        {"a": ("04a", "04a", 278, 1095), "c1": ((529569.51, 180812.6), (529569.02, 180810.58), 0, 1), "c2": ((529569.02, 180810.58), (529569.56, 180808.51), 0, 1),
         "b": ("04b", "04b", 110, 735)})
T = 15.7
h.mass([(h.zone("a", -5, 30, -2, 3.2), T - .3, P, "slate"), (None, 19.1, S, "slate")])
LV = ((12.55, 13.95), (9.05, 11.3), (5.25, 7.8))


def bands(f, W):
    f.box(K, 0, W, 4.75, 5.05, 0, .12, (4,))
    for y in (8.7, 12.1):
        f.box(D, 0, W, y - .2, y + .18, 0, .12, (4,))
    f.cornice(D, 0, W, 14.95, T, .15, ends=False)
    f.box(D, 0, W, T, T + .06, -.45, .15)


# Archer Street.
f = h.use("a")
X, W = h.X, h.W
ws = [[h.R(a, b, *LV[0]) for a, b in ((330, 447), (577, 627), (700, 825), (892, 1015))],
      [h.R(a, b, *LV[1]) for a, b in ((325, 445), (512, 637), (703, 830), (895, 1022))], [h.R(a, b, *LV[2]) for a, b in ((318, 443), (512, 640))]]
flat = [w for r in ws for w in r]
doors = [h.R(310, 422, 0, 2.15), h.R(518, 582, 0, 4.1), h.R(735, 800, 0, 2.9)]
h.face(P, 5, T, flat)
h.face(K, DEEP, 5, doors)
for r, row in enumerate(ws):
    for i, w in enumerate(row):
        n = 2 if (r, i) == (0, 1) else 3
        h.pane(w, P, n, 2, sill=None, split=.68)
        if (r, i) in ((2, 1), (1, 3)):
            x0, y0, x1, y1 = w.bounds
            for k in range(0 if r == 2 else 1, 3):
                a = x0 + .08 + k * (x1 - x0 - .12) / 3
                f.box(D, a, a + (x1 - x0) / 3 - .1, y0 + .07, y0 + (y1 - y0) * .66, -.13, -.1, (0, 1, 3, 4, 5))
        f.box(P, w.bounds[0] - .1, w.bounds[2] + .1, w.bounds[3] + .05, w.bounds[3] + .17, 0, .06, (4,))
bands(f, W)
for a, b in ((278, 306), (450, 500), (643, 693), (838, 888), (1040, 1095)):
    a, b = X(a), X(b)
    for y0, y1 in ((5.05, 8.5), (8.88, 11.9), (12.28, 14.95)):
        f.box(B, a, b, y0, y1, 0, .07, (0, 1, 4))
        f.box(B, a - .05, b + .05, y1 - .55, y1 - .4, 0, .12, (4,))
    for y in (8.7, 12.1, 15.3):
        f.box(D, a - .07, b + .07, y - .22, y + .22, 0, .17, (4,))
    f.box(K, a, b, 0, 4.75, 0, .07, (0, 1, 4))
for a, b in ((318, 443), (700, 850)):
    f.railing("sash", X(a) - .1, X(b) + .1, 5.1, 5.85, .13, .3)
h.leaves(doors[0], K, D, 2, glass=None)
h.leaves(doors[1], K, D, 1, low=2.3, top=.2)
h.leaves(doors[2], K, D, 1, glass=None)
for a, b in ((585, 640), (915, 1005)):
    for k in range(4):
        f.box(D, X(a), X(b), 3.55 + k * .22, 3.68 + k * .22, 0, .05, (4,))
f.beam("iron", (X(870), 6.0), (X(890), 6.9), .05, .05, .1)
f.lathe("iron", X(893), .1, [(.05, 6.95), (.3, 6.65), (.26, 6.6)], 6)
# The rounded corner.
for c in ("c1", "c2"):
    f = h.use(c)
    W = h.W
    w = [s.box(W * .22, a, W * .78, b) for a, b in LV[:2]]
    h.face(P, 5, T, w)
    h.face(K, DEEP, 5, [])
    for x in w:
        h.pane(x, P, 2, 2, sill=None, split=.68)
    bands(f, W)
f = h.use("c1")
h.mansard(P, .1, h.W + 1.6, T, 18.3, .5, .8, 2.6)
f.box(D, 0, h.W + 1.7, 17.7, 17.95, -2.7, -.45)
# Dormer at the left of Archer Street, with the chimney.
f = h.use("a")
h.dorm(P, X(312), X(455), T, 17.6, -3.4, -.5, .5, P, 2, 2)
h.flue(P, "a", X(284), X(308), .8, 2.2, T - .4, 18.8, 2)
# Great Windmill Street.
f = h.use("b")
X, W = h.X, h.W
ca = [h.R(213, 300, a, b) for a, b in ((7.7, 9.5), (10.9, 12.9), (14.5, 16))]
cb = [h.R(395, 470, a, b) for a, b in ((7.3, 9.4), (10.8, 13), (14.5, 16))]
cc = [h.R(596, 632, a, b) for a, b in ((10.6, 12.8), (14.6, 16.3))]
low = [h.R(375, 440, 1.9, 3.5), h.R(560, 650, 0, 3.0)]
h.face(S, 6.6, 19.3, ca + cb + cc)
h.face(K, DEEP, 6.6, low)
for w in ca + cb + cc:
    h.pane(w, S, 2, 2, sill=None, split=.66)
    x0, y0, x1, y1 = w.bounds
    f.box(S, x0 - .12, x1 + .12, y0 - .2, y0, 0, .12, (4,))
    f.box(S, x0 - .12, x1 + .12, y1 + .1, y1 + .3, 0, .12, (4,))
a, b = X(180), X(345)
for y in (10.1, 13.6):
    f.cornice(D, a - .1, b + .15, y, y + .5, .4)
for q in (a, b - .55):
    for k in range(12):
        y = 7.3 + k * .72
        if not (9.9 < y + .25 < 10.7 or 13.4 < y + .25 < 14.2):
            f.box(S, q, q + .55, y, y + .55, 0, .1, (1, 3, 4, 5) if q > a else (1, 4, 5))
f.cornice(S, 0, W, 17.9, 19.3, .7)
for c in (350, 490, 600):
    f.box(S, X(c) - .2, X(c) + .2, 16.3, 18.1, 0, .4, (4,))
f.box(S, X(350) - .2, X(350) + .2, 6.9, 16.3, 0, .1, (0, 1, 4))
f.gable(S, a - .2, b + .3, 17, .8, 0, .75)
# The tower over the left bay.
f.box(S, a + .1, b + .1, 19.1, 21.6, -3.2, -.1, (0,))
f.box(S, a - .05, b + .25, 21.6, 21.85, -3.3, .05)
f.relief(D, h.arch(245, 315, 19.6, 21.1), -.07, -.07, "none")
# The black front of the club.
f.gable(D, X(130), X(310), 6.75, .85, 0, .3)
f.box(K, 0, W, 4.9, 6.6, 0, .15, (4,))
f.box(D, 0, W, 6.6, 6.78, 0, .3, (4,))
for y in (5.02, 6.42):
    f.box("sash:red", X(115), W - .1, y, y + .05, .15, .17, (0, 1, 4))
f.box("sash:red", X(115), X(115) + .05, 5.02, 6.42, .15, .17, (0, 1, 4))
h.sign("NIGHT", X(185), X(275), 5.45, 6.05, .15, "sash:red", .13)
h.sign("CLUB", X(325), X(420), 5.45, 6.05, .15, "sash:red", .13)
h.pane(low[0], K, 1, 1, -.2, sash=D, sill=None)
f.box("lamp", low[0].bounds[0] + .25, low[0].bounds[0] + .6, 2.5, 2.8, -.17, -.12, (4,))
f.box(P, low[1].bounds[0] - .2, low[1].bounds[0], 0, 3.2, 0, .08, (4,))
f.box(P, low[1].bounds[0] - .2, low[1].bounds[2] + .15, 3.0, 3.3, 0, .1, (4,))
h.leaves(low[1], P, D, 2, -.4)
h.blade("slate", X(108), 7.6, 13.9, .25, 1.45, [("WINDMILL", .5, "sash:red", .75)])
f.box(K, X(640), W + .1, 6.78, 17.9, 0, .5, ())
h.stack(f, "WINDMILL", (X(640) + W) / 2, 7.2, 17.3, .5, "sash:red", 1.0)
h.save()
