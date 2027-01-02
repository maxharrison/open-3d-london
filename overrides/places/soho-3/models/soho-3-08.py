from big_r1 import *

B, C, R, O, K, W2 = "brick", "stone", "stucco:red", "brick:old", "sash:black", "wood"
KINK = (529621.13, 180803.49)
h = Big("08", BASE | {B: (0x6c433a, 0, .9), C: (0xd6cdbd, 0, .8), R: (0x8f4038, 0, .85), O: (0x6b5d4c, 0, .9), K: (0x1f2123, 0, .5),
                      W2: (0x6a3f28, 0, .6), "sash:blue": (0x2f4358, 0, .5), "lamp": (0xffca7a, 0, .4)},
        {"a1": ("08a", KINK, 293, 893), "a2": (KINK, "08a", 650, 1090), "b": ("08b", "08b", 135, 945), "c": ("08c", "08c", 150, 440)})
P = 10.9
back = h.zone("a1", -9, 15, -2, 9).union(h.zone("a2", -1, 16, -2, 9))
edge = h.zone("a1", -9, 15, -2, 1.9).union(h.zone("a2", -1, 16, -2, 1.9)).simplify(.3)
h.mass([(h.zone("b", -9, 30, -2, 7.5), 13.8, R, "slate"), (h.zone("c", -2, 9, -2, 11), 11.6, O, "slate"), (edge, P - .2, B, "slate"), (back, 14.6, B, "slate"), (None, 15, B, "slate")])


def trim(f, W, holes):
    for y, t in ((4.15, .18), (8.05, .12), (7.0, .12)):
        f.box(C, 0, W, y, y + t, 0, .07, (4,))
    f.cornice(C, 0, W, 10.0, 10.5, .15, ends=False)


def frame(w, ped=False):
    """The stone frame of a window."""
    f = h.f
    x0, y0, x1, y1 = w.bounds
    if ped:
        f.box(C, x0 - .19, x1 + .19, y1 + .09, y1 + .23, 0, .13, (4,))
        f.gable(C, x0 - .19, x1 + .19, y1 + .23, .5, 0, .13)


# Shaftesbury Avenue, left of the bend.
f = h.use("a1")
X, W = h.X, h.W
first = [h.R(a, b, 4.9, 6.8) for a, b in ((350, 386), (466, 496), (580, 612), (704, 738), (813, 848))]
second = [h.R(a, b, 8.25, 9.75) for a, b in ((354, 384), (440, 467), (503, 530), (583, 615), (706, 738), (814, 848))]
first, second = ([w.buffer(.13, join_style="mitre") for w in q] for q in (first, second))
doors = [h.R(305, 380, 0, 2.7), h.arch(440, 512, 0, 3.75, 4), h.R(565, 615, 0, 2.6), h.arch(678, 742, 0, 3.6, 4), h.arch(806, 872, 0, 3.6, 4)]
gab = [h.arch(a, b, 11.3, 12.75, 4) for a, b in ((434, 462), (473, 503), (514, 542))]
g0, g1 = X(395), X(565)
h.face(B, DEEP, P, first + second + doors)
h.face(C, P, 14.9, gab, 0, g0, g1)
for w in first + second:
    h.pane(w, C, 2, 2, -.18, .2, sash=C, sill=None, split=.62)
    frame(w, w in first and w is not first[1])
trim(f, W, 0)
for w in gab:
    h.pane(w, C, 1, 1, -.25, sill=None)
# Stone ground floor and arches.
piers = [(293, 305), (380, 440), (512, 565), (615, 678), (742, 806), (872, 893)]
for a, b in piers:
    a, b = X(a), X(b)
    f.box(C, a, b, .6, 2.65, 0, .07, (0, 4))
    f.box(K, a, b, 0, .6, 0, .09, (0, 4))
for w in (doors[1], doors[3], doors[4]):
    ring = w.buffer(.28, join_style="mitre", mitre_limit=2).difference(w).intersection(s.box(0, 2.65, W, 9))
    f.relief(C, ring, 0, .09)
    h.leaves(w, C, W2, 2, -.45)
for w in (doors[0], doors[2]):
    h.leaves(w, C, W2, 2, -.35)
# The carved stone entrance below the gable.
f.relief(C, s.box(g0, 2.65, g1, 4.15).difference(doors[1].buffer(.28, join_style="mitre", mitre_limit=2)), 0, .05)
f.box(C, X(430), X(530), 6.95, 7.95, 0, .55)
f.box(C, X(425), X(535), 7.95, 8.1, 0, .62)
f.box(C, X(448), X(512), 6.55, 6.95, 0, .35, (4,))
for a, b in ((395, 448), (512, 560)):
    f.relief(C, h.segment(X(a), X(b), 4.9, .45, .25, 4), 0, .1)
for a, b in ((305, 385), (555, 617)):
    f.box(C, X(a), X(b), 4.15, 4.85, 0, .15, (4,))
# Gable with the name of the theatre.
for k in range(4):
    c = (X(428), X(467), X(508), X(547))[k]
    f.box(C, c - .07, c + .07, 11.3, 12.2, -.05, .07, (4,))
f.box(C, g0, g1, 11.0, 11.2, 0, .14, (4,))
f.box(R, X(425), X(537), 13.0, 13.75, 0, .08, (4,))
h.sign("LYRIC THEATRE", X(432), X(530), 13.16, 13.6, .08, "sash", .17)
f.cornice(C, g0 - .2, g1 + .2, 14.4, 14.9, .3)
c, half = (g0 + g1) / 2, (g1 - g0) / 2
f.relief(C, s.Polygon([(g0 - .2, 14.9), (g1 + .2, 14.9), (c, 18.0)]), -.45, .12)
f.relief(B, s.Polygon([(g0 + .5, 15.1), (g1 - .5, 15.1), (c, 17.2)]), .14, .14, "none")
for q, r, y in ((0, .5, 15.8), (0, .3, 16.4)):
    f.bump(C, c + q, y, r, .14, .12, 5)
f.box(C, c - .25, c + .25, 17.5, 18.5, -.4, .2)
# Roof behind the gable, as a ridge.
f.m.add("slate", [[f.at(g0 - .2, 14.9, -.3), f.at(c, 18, -.3), f.at(c, 18, -6)], [f.at(g0 - .2, 14.9, -.3), f.at(c, 18, -6), f.at(g0 - .2, 14.9, -6)],
                  [f.at(g1 + .2, 14.9, -.3), f.at(c, 18, -6), f.at(c, 18, -.3)], [f.at(g1 + .2, 14.9, -.3), f.at(g1 + .2, 14.9, -6), f.at(c, 18, -6)],
                  [f.at(g0 - .2, 14.9, -6), f.at(c, 18, -6), f.at(g1 + .2, 14.9, -6)]])
f.box(C, g0, g1, P - .3, 14.9, -6, -.44, (0,))
h.mansard("slate", 0, W, P - .2, 14.6, .5, 1.8, 2.4)
for a, b in ((330, 388), (572, 625), (697, 748), (806, 857)):
    h.dorm(C, X(a), X(b), P, 13.0, -2.2, -.15, .8, rows=1)
for a, b in ((293, 330), (625, 697), (748, 806), (857, 893)):
    h.balusters(C, X(a), X(b), P, 11.55, -.2, .65)
h.flue(B, "a1", X(600), X(640), 2.0, 4.6, 12, 15.9, 3)
for a in (653, 757):
    f.box(K, X(a), X(a) + .1, .1, 10, .0, .12, (0, 1, 4))
# Right of the bend, with the canopy.
f = h.use("a2")
X, W = h.X, h.W
first = [h.R(a, b, 5.2, 7.0) for a, b in ((707, 762), (835, 885), (958, 1014))]
second = [h.R(a, b, 8.4, 9.9) for a, b in ((710, 762), (835, 885), (960, 1014))]
first, second = ([w.buffer(.13, join_style="mitre") for w in q] for q in (first, second))
doors = [h.R(a, b, 0, 2.7) for a, b in ((700, 775), (815, 900), (940, 1020))]
h.face(B, DEEP, P, first + second + doors)
for w in first + second:
    h.pane(w, C, 2, 2, -.18, .2, sash=C, sill=None, split=.62)
    frame(w, w in (first[0], first[2]))
trim(f, W, 0)
for w in doors:
    h.leaves(w, C, W2, 3, -.3)
for a, b in ((650, 700), (775, 815), (900, 940), (1020, 1090)):
    f.box(C, X(a), X(b), .5, 2.9, 0, .07, (0, 4))
    f.box(K, X(a), X(b), 0, .5, 0, .09, (0, 4))
    f.box(K, X(a) + .15, X(b) - .15, 1.0, 2.4, .07, .11, (4,))
h.awning("slate", 0, W, 4.1, 3.45, 2.1, .4)
f.box("stucco:red", 0, W, 3.05, 3.42, 2.1, 2.14)
h.balusters(C, 0, W, 4.25, 5.1, .02, .6)
for a in (652, 785, 945, 1078):
    f.box(C, X(a) - .2, X(a) + .2, 4.25, 5.25, -.1, .15, (4,))
# Turret with two arches over a balcony.
t0, t1 = X(757), X(968)
ar = [h.arch(a, b, 11.5, 13.3, 4) for a, b in ((790, 850), (874, 932))]
f.box(C, t0, t1, P - .2, 14.2, -2.6, -.45, (0,))
h.face(C, P, 14.2, ar, 0, t0, t1)
for w in ar:
    f.reveal(C, w, -.44, 0)
    f.relief(K, w, -.43, -.43, "none")
    f.relief(C, w.buffer(.16, join_style="mitre", mitre_limit=2).difference(w).intersection(s.box(0, 12.2, W, 99)), 0, .08)
f.box(C, t0 - .2, t1 + .2, 14.0, 14.3, -2.7, .2)
f.box(C, X(800), X(922), 14.3, 15.2, -1.6, -.05, (0,))
f.gable(C, X(795), X(927), 15.2, 1.4, -1.6, .05)
f.gable(B, X(815), X(907), 15.3, .95, 0, .08)
f.box(C, X(780), X(950), 11.0, 11.95, -.1, .75)
f.box(C, X(790), X(940), 10.55, 11.0, 0, .45)
for a, b in ((665, 757), (968, 1065)):
    f.box(C, X(a), X(b), P, 11.9, -.45, 0, (0,))
    f.relief(B, s.Point((X(a) + X(b)) / 2, 11.4).buffer(.3, quad_segs=1), .01, .01, "none")
for a in (652, 1055):
    f.box(C, X(a), X(a) + .5, P, 12.5, -.5, .05, (0,))
h.mansard("slate", 0, W, P - .2, 14.6, .5, 1.8, 2.4)
# The large advert stays a plain board.
c = X(855)
f.m.hexa(K, [f.at(c - 1.9, 6.1, .2), f.at(c - .1, 6.1, 1.9), f.at(c + .1, 6.1, 1.9), f.at(c + 1.9, 6.1, .2), f.at(c - 1.9, 9.0, .2), f.at(c - .1, 9.5, 1.9), f.at(c + .1, 9.5, 1.9), f.at(c + 1.9, 9.0, .2)])
h.blade("sash:blue", c, 12.0, 16.4, .9, 1.9, [("LYRIC", .5, "sash", .6)], .22)
# Great Windmill Street: red painted back.
f = h.use("b")
X, W = h.X, h.W
Y = lambda p: (850 - p) / 50
cols = ((196, 260), (336, 400), (474, 538), (611, 674), (745, 808))
ws = [h.R(a, b, 11.4, 12.65) for a, b in cols] + [h.R(a, b, 9.0, 10.45) for i, (a, b) in enumerate(cols) if i != 1] + [h.R(a, b, 6.45, 7.7) for i, (a, b) in enumerate(cols) if i != 1]
ws += [h.R(336, 400, 6.7, 9.2)] + [h.R(a, b, 2.1 if i < 2 else 3.0, 4.6) for i, (a, b) in enumerate(cols)] + [h.R(888, 910, a, b) for a, b in ((11.3, 12.2), (7.8, 8.9), (4.95, 6.1))]
low = [h.R(a, b, .8, 1.7) for a, b in ((487, 550), (618, 655))]
door = h.R(875, 930, .2, 2.95)
h.face(R, DEEP, 14.1, low + [door], 0, 0, W)
for w in ws:
    wide = w.bounds[2] - w.bounds[0] > .8
    h.pane(w, R, 2 if wide else 1, 2, -.12, sill="sash", flush=True)
for w in low:
    h.pane(w, R, 2, 1, -.12, glass="lamp", sill=None)
h.leaves(door, R, K, 2, glass=None)
f.box(C, 0, W, 13.85, 14.15, -.45, .12)
f.box("sash", 0, W, 6.3, 6.42, 0, .06, (4,))
f.box(K, X(200), X(822), 4.8, 6.3, 0, .15, (4,))
for a in (430, 708):
    f.box(K, X(a), X(a) + .11, .6, 11, 0, .13, (0, 1, 4))
f.box(C, X(180), X(830), .2, .5, 0, .12, (4,))
f.railing("iron", X(180), X(860), .5, 2.4, .12, .7)
# Archer Street: narrow old house.
f = h.use("c")
X, W = h.X, h.W
cols = ((190, 232), (273, 318), (358, 405))
ws = [h.R(a, b, y0, y1) for a, b in cols for y0, y1 in ((9.4, 10.9), (6.8, 8.25), (3.7, 5.5))]
gates = [h.R(165, 208, 0, 2.45), h.R(220, 322, 0, 2.45), h.R(335, 428, 0, 2.45)]
h.face(O, DEEP, 11.9, gates)
for k, w in enumerate(ws):
    h.pane(w, O, 1, 2, -.14, sash=K, sill=None, flush=True)
    f.box(K, w.bounds[0] - .08, w.bounds[2] + .08, w.bounds[1] - .14, w.bounds[1], 0, .08, (4,))
    f.box(B, w.bounds[0] - .05, w.bounds[2] + .05, w.bounds[3], w.bounds[3] + .18, 0, .02, (4,))
    if k % 3 == 2:
        for q in range(1, 4):
            x = w.bounds[0] + q * (w.bounds[2] - w.bounds[0]) / 4
            f.box(K, x - .012, x + .012, 3.7, 5.4, 0, .075, (0, 1, 4))
for w in gates:
    h.leaves(w, B, K, 2 if w.area > 3 else 1, -.5, None)
f.relief(B, s.box(0, 0, W, 2.8).difference(s.union_all(gates)), 0, .03)
f.box(C, 0, W, 11.9, 12.0, -.45, .05)
h.save()
