from block import *

_box = Front.box


def lean(f, name, s0, s1, h0, h1, d0, d1, skip=()):
    """Thin trim keeps only the faces that are seen."""
    if not skip and d0 >= -.05:
        skip = (4, 0 if h1 < 2.2 else 1) + ((3, 5) if s1 - s0 > 4 * (h1 - h0) else ())
    _box(f, name, s0, s1, h0, h1, d0, d1, skip)


def win(h, shape, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
    f = h.f
    x0, h0, x1, h1 = shape.bounds
    f.reveal(wall, shape, d, 0)
    f.relief(glass, shape, d, d, "none")
    f.relief(wood, shape.difference(shape.buffer(-.07, join_style="mitre")), d + .02, d + .02, "none")
    if cols > 1:
        f.relief(wood, s.box((x0 + x1) / 2 - .02, h0, (x0 + x1) / 2 + .02, h1).intersection(shape), d + .02, d + .02, "none")
    if rows > 1:
        f.relief(wood, s.box(x0, (h0 + h1) / 2 - .025, x1, (h0 + h1) / 2 + .025).intersection(shape), d + .025, d + .025, "none")
    if sill:
        f.box(sill, x0 - .07, x1 + .07, h0 - .1, h0, -.05, .09, (0, 3, 4, 5))


def flat(h, shape, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
    """Upper windows lie on the whole wall, which saves the triangles of the openings."""
    x0, h0, x1, h1 = shape.bounds
    if h0 < 4:
        return win(h, shape, wall, cols, rows, d, sill, wood, split, glass)
    f = h.f
    f.relief(wood, shape, .008, .008, "none")
    f.relief(glass, shape.buffer(-.07, join_style="mitre"), .016, .016, "none")
    if cols > 1:
        f.relief(wood, s.box((x0 + x1) / 2 - .025, h0, (x0 + x1) / 2 + .025, h1).intersection(shape), .024, .024, "none")
    if rows > 1:
        f.relief(wood, s.box(x0, (h0 + h1) / 2 - .03, x1, (h0 + h1) / 2 + .03).intersection(shape), .028, .028, "none")
    if sill:
        f.box(sill, x0 - .07, x1 + .07, h0 - .1, h0, -.05, .09, (0, 3, 4, 5))


_face = Block.face


def face(h, name, h0, h1, holes, *a, **k):
    _face(h, name, h0, h1, [q for q in holes if q.bounds[1] < 4], *a, **k)


Block.face = face
Front.box = lean
Block.win = flat

B, O, C, D = "brick", "stucco:orange", "stone", "brick:light"
h = Block("38", BASE | {B: (0x693429, 0, .9), D: (0x85402c, 0, .9), O: (0xcf5228, 0, .85), C: (0xd5cfbf, 0, .8),
                        "sash:green": (0x3f6a38, 0, .8), "wood": (0x6e4428, 0, .7)}, [(148, 762, 850, 215)], 12.1)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 4.2
h.body(B, head, floor="wood")
cols = ((214, 268), (368, 425), (467, 525), (629, 690))
wins = [h.rect(a, b, *r) for r in ((268, 348), (438, 540)) for a, b in cols]
h.face(B, Y(585), H, wins)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 3, 4, -.13, C)
for a, b in cols[1:3]:
    f.box("sash:green", X(a + 8), X(b - 8), Y(348), Y(325), -.05, .08)
for a in (150, 288, 570, 728):
    f.box(D, X(a), X(a + 32), Y(562), Y(235), 0, .1)
    f.box(C, X(a), X(a + 32), Y(268), Y(232), .1, .14, (4,))
f.box(C, 0, W, Y(585), Y(562), 0, .1, (4,))
f.cornice(C, 0, W, Y(232), Y(205), .35, ends=False)
for a, b in ((348, 445), (450, 535)):
    f.gable(C, X(a), X(b), Y(225), .45, 0, .12, True)
# Balustrades, side dormers and the gable.
for a, b in ((190, 283), (610, 710)):
    f.box(C, X(a), X(b), Y(172), Y(160), -.25, .05)
    for k in range(4):
        c = X(a) + (k + .5) * (X(b) - X(a)) / 4
        f.box(C, c - .07, c + .07, H, Y(172), -.16, -.04, (0, 1))
for a in (148, 283, 568, 710):
    f.box(C, X(a), X(a + 42), H, Y(150), -.35, .06)
for a, b in ((228, 300), (610, 708)):
    f.box(C, X(a), X(b), H, Y(90), -1.3, -.6)
    f.gable(C, X(a), X(b), Y(90), .6, -1.3, -.55, True)
    w = h.rect(a + 18, b - 18, 120, 172)
    f.relief("glass", w, -.59, -.59, "none")
    f.box("sash", (X(a) + X(b)) / 2 - .02, (X(a) + X(b)) / 2 + .02, Y(172), Y(120), -.59, -.57, (4,))
g = s.Polygon([(X(295), H), (X(598), H), (X(585), Y(115)), (X(545), Y(35)), (X(495), Y(0)), (X(390), Y(0)), (X(338), Y(45)), (X(305), Y(130))])
gw = [h.rect(a, b, 85, 165) for a, b in ((374, 431), (459, 517))]
f.relief(B, g.difference(s.union_all(gw)), -.12, -.12, "none")
f.relief(B, g, -.6, -.12, "all", False)
f.relief(C, g.difference(g.buffer(-.18, join_style="mitre")).difference(s.box(0, 0, W, H + .2)), -.12, -.04)
for w in gw:
    h.win(w, B, 3, 3, -.22, C)
h.prism("slate", h.slab(1.4, 6), H - .35, 14.7)
# Ground floor: two arched windows with white stones, and the door case.
arches = [f.opening((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, Y(756), Y(636), True, 7) for a, b in ((398, 522), (608, 712))]
door = h.rect(219, 273, 680, 848)
h.face(O, DEEP, Y(585), arches + [door], .02)
for w in arches:
    h.win(w, O, 4, 4, -.14, None, "sash", False, "clear")
    x0, y0, x1, y1 = w.bounds
    r, c = (x1 - x0) / 2, (x0 + x1) / 2
    yc = y1 - r
    for a in np.radians([0, 45, 90, 135, 180]):
        p = lambda q, d: (c + q * np.cos(a + d), yc + q * np.sin(a + d))
        f.relief(C, s.Polygon([p(r, -.13), p(r + .5, -.1), p(r + .5, .1), p(r, .13)]), .035, .07)
    for k in range(3):
        y = y0 + k * (yc - y0) / 3
        for e, sg in ((x0, -1), (x1, 1)):
            f.box(C, *sorted((e, e + sg * (.45 if k % 2 == 0 else .3))), y, y + .3, .02, .06, (4,))
    f.box("iron", x0, x1, y0 - .25, y0 - .03, .02, .14)
    f.box("sash:green", x0 + .1, x1 - .1, y0 - .03, y0 + .2, .03, .12, (0, 3, 4, 5))
    f.box('wood', c - .4, c + .4, .04, .76, -1.2, -.6, (0, 4))
h.door(door, O, "iron", 0, -.35, False, C)
for a in (170, 276):
    f.box(C, X(a), X(a + 28), 0, Y(668), .02, .13)
f.box(C, X(165), X(310), Y(668), Y(645), .02, .14)
f.gable(C, X(148), X(315), Y(645), .75, 0, .14, True)
f.box("iron", X(181), X(284), Y(680) + .02, Y(610), .02, .145, (4,))
h.sign("SACRED", X(186), X(279), Y(640), Y(628), .147, "sash", .17)
h.sign("GROUNDS", X(186), X(279), Y(660), Y(648), .147, "sash", .17)
h.goods(4, 11, (1.8,), ("sash", "wood", O), 4)
h.lights(3, 11, 3.2, -.9, 3, "sash")
h.chimneys(B, H)
h.save()
