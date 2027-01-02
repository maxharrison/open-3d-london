from block import *

B, G, C, D = "brick", "green", "stucco:cream", "brick:brown"
h = Block("01", BASE | {B: (0x76664a, 0, .9), D: (0x655444, 0, .9), C: (0xe2e0d8, 0, .85), G: (0x334a24, 0, .45),
                        "iron:dark": (0x17191a, .2, .5), "wood": (0x6a3c28, 0, .7), "lamp": (0xffc060, 0, .4), "red": (0xb02c24, 0, .6)},
          [(130, 762, 765, -34), (140, 605, 750, 80)])
H, K, BH, head = h.H, "iron:dark", 10.5, 3.0
split = h.X(505)
h.parts(head, [(0, split, H, B, "slate"), (split, h.W, BH, D, "slate")], floor="wood")

def pediment(f, w):
    x0, _, x1, y1 = w.bounds
    f.gable(C, x0 - .2, x1 + .2, y1 + .08, .45, 0, .12)

def win(w, wall):
    f = h.f
    x0, y0, x1, y1 = w.bounds
    f.reveal("sash", w, -.14, 0)
    f.relief("glass", w, -.14, -.14, "none")
    f.box("sash", x0, x1, (y0 + y1) / 2 - .03, (y0 + y1) / 2 + .03, -.14, -.11, (3, 4, 5))
    f.box(C, x0 - .1, x1 + .1, y0 - .12, y0, 0, .07, (0, 3, 4, 5))

def upper(x0, x1, cols, s0, s1):
    f = h.f
    rows = [[s.box(h.X(a), lo, h.X(b), hi) for a, b in cols] for lo, hi in ((4.9, 7.1), (8.35, 9.85), (10.75, 11.9))]
    holes = [w for r in rows for w in r]
    h.face(B, head, H, holes, s0=s0, s1=s1)
    for w in holes:
        win(w, B)
    for w in rows[0]:
        pediment(f, w)
    for y in (4.6, 10.2):
        f.box(C, s0, s1, y, y + .22, 0, .07, (4,))
    f.box(C, s0, s1, H - .75, H, 0, .12, (4,))
    for e in (x0, x1):
        t = 1 if e == x0 else -1
        f.relief(C, s.union_all([s.box(min(e, e + t * w), 4.85 + k * .6, max(e, e + t * w), 5.4 + k * .6)
                                 for k, w in enumerate((.28, .42) * 6)]), .03, .03, "none")

def pub(shopholes, doors, s0, s1):
    f = h.f
    h.face(G, DEEP, head, shopholes + doors, .03, s0, s1)
    for w in shopholes:
        f.reveal(G, w, -.16, 0)
        f.relief("clear", w, -.16, -.16, "none")
    for w in doors:
        f.reveal(G, w, -.2, 0)
        f.relief(K, w, -.2, -.2, "none")
    f.box(G, s0, s1, head, 4.35, -.2, .07)
    f.box(G, s0, s1, 4.35, 4.6, 0, .13, (4,))

# Archer Street: the pub, then the lower brown house.
h.use(0)
f, X, W = h.f, h.X, h.W
upper(0, split, [(232, 300), (365, 427)], 0, split)
wins = [s.box(X(245), .9, X(315), 2.75), s.box(X(345), .9, X(420), 2.75)]
pub(wins, [s.box(X(150), .1, X(218), 2.9)], 0, split)
f.box("iron:dark", X(134), X(276), 3.52, 4.03, .05, .075, (0, 4))
h.sign("BE AT ONE", X(140), X(270), 3.6, 3.95, .08, "stone", .16)
f.box("sash", X(283), X(345), 5.05, 5.45, 0, .03)
cols = [(538, 598), (645, 705)]
rows = [s.box(X(a), lo, X(b), hi) for lo, hi in ((3.9, 5.7), (7.35, 8.95)) for a, b in cols]
h.face(D, head, BH, rows, s0=split)
for w in rows:
    f.reveal("sash", w, -.14, 0)
    f.relief("glass", w, -.14, -.14, "none")
    f.box(C, w.bounds[0] - .1, w.bounds[2] + .1, w.bounds[1] - .12, w.bounds[1], 0, .07, (0, 3, 4, 5))
shop, door = s.box(X(520), .65, X(660), 2.6), s.box(X(675), .05, X(735), 2.9)
h.face(G, DEEP, head, [shop, door], .02, split)
f.reveal(G, shop, -.16, 0)
f.relief("clear", shop, -.16, -.16, "none")
f.reveal(G, door, -.2, 0)
f.relief(K, door, -.2, -.2, "none")
f.box(G, split, W, head, 3.45, -.2, .06)
f.box(G, split, W, 2.78, head, .02, .1, (4,))
f.box(C, split, W, 3.45, 3.75, 0, .03)
f.box("stone", split, W, BH, BH + .1, -.4, .06)
for a in (545, 660):
    f.box("slate", X(a), X(a + 70), BH, BH + 1.2, -1.6, -.7, (0,))
    f.relief("glass", s.box(X(a + 10), BH + .25, X(a + 60), BH + .95), -.69, -.69, "none")

# Great Windmill Street.
h.use(1)
f, X, W = h.f, h.X, h.W
upper(0, W, [(210, 252), (338, 383), (475, 522)], 0, W)
x0, x1 = X(182), X(300)
for a in (248,):
    f.box("sash", X(a), X(a) + .05, 8.35, 9.85, -.1, -.08, (4,))
wins = [s.box(X(a), .9, X(b), 2.7) for a, b in ((220, 297), (400, 462), (485, 575))]
pub(wins, [s.box(X(148), .1, X(186), 2.5), s.box(X(320), .1, X(376), 2.75)], 0, W)
h.sign("BE AT ONE", X(455), X(590), 3.62, 3.97, .08, "stone", .16)
f.box("iron:dark", X(152), X(205), 3.45, 4.0, .07, .11)
h.sign("BAR", X(157), X(200), 3.56, 3.88, .112, "red", .18)
f.box("sash", X(532), X(574), 4.75, 5.4, 0, .03)

# The rounded corner, cut flat here.
o = h.j["origin"]
g = Front(h.m, (529560.77 - o[0], 180820.68 - o[1]), (529562.73 - o[0], 180820.51 - o[1]), inside=h.mid)
L = g.length
g.box(C, 0, L, head, H, -.06, .02, (4,))
g.box(G, 0, L, -1.6, 4.6, -.06, .04, (4,))
g.box("glass", .35, L - .35, .9, 2.7, .04, .05, (4,))
g.box(K, .35, L - .35, 5.0, 7.4, .02, .08, (4,))
g.box(C, 0, L, H - .75, H, .02, .14, (4,))

h.use(0)
h.lights(.6, 5.5, 2.3, -.8, 2)
h.use(1)
h.lights(2.5, 9.0, 2.3, -.8, 2)
h.save()
