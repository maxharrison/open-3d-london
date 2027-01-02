from block import *

# Fewer triangles: trim without the ends that nobody sees, and coarser letters and goods.
_box, _goods = Front.box, Block.goods
def _thin(f, name, s0, s1, h0, h1, d0, d1, skip=()):
    if d0 == 0 and d1 <= .06:      # low trim is a flat patch
        return f.relief(name, s.box(s0, h0, s1, h1), d1, d1, "none")
    if not skip and d0 >= -.17 and d1 <= .16:
        skip = (4, 3, 5) if h1 - h0 < .2 else (4, 0, 1) if s1 - s0 < .3 and h1 - h0 > .6 else ()
    _box(f, name, s0, s1, h0, h1, d0, d1, skip)
def _sign(h, word, x0, x1, h0, h1, d, name="sash", thick=.15):
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.05), d + .015, d + .015, "none")
Front.box, Block.sign = _thin, _sign
Block.goods = lambda h, x0, x1, shelves, names, n=8, *a: _goods(h, x0, x1, shelves, names, max(3, n // 2), *a)
A, B, P, R = "brick", "brick:old", "stucco", "brick:arch"
h = Block("76", BASE | {"wood": (0x6a4c33, 0, .7), "lamp": (0xffc060, 0, .4), A: (0x864335, 0, .9), B: (0x643128, 0, .9), P: (0xe2e2dc, 0, .8), R: (0x8e4736, 0, .9)}, [(115, 885, 899, 215)], 14.8)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
mid = X(492)
head = Y(662)
low = Y(268)
h.parts(head, [(0, mid, H, A, "slate"), (mid, W, low, B, "slate")])
h.use(0)
# The pale house.
big = [s.box(X(207), Y(405), X(455), Y(305)), s.box(X(205), Y(608), X(450), Y(478))]
gw = [s.box(X(178), Y(792), X(228), Y(697)), s.box(X(263), Y(826), X(337), Y(702)), s.box(X(373), Y(826), X(445), Y(702))]
h.face(A, Y(628), H, big, s1=mid)
h.face(P, DEEP, Y(628), gw, .02, s1=mid)
for w in big:
    x0, y0, x1, y1 = w.bounds
    h.win(w, A, 1, 3, -.16, None, "sash", False)
    for k in (1, 2, 3):
        c = x0 + (x1 - x0) * k / 4
        line(f, "sash", (c, y0), (c, y1), .14, -.1)
    f.box("stone", x0 - .35, x1 + .3, y1 + .2, y1 + .7, 0, .14, (4,))
    f.box("stone", x0 - .35, x1 + .3, y0 - .3, y0 - .1, 0, .12, (4,))
for py in (285, 430):
    for a, b in ((115, 170), (466, 490)):
        h.f.box("stone", X(a), X(b), Y(py + 13), Y(py), 0, .03)
for w in gw:
    h.win(w, P, 3, 3, -.14, None, "sash", False, "clear")
f.cornice(P, 0, mid, Y(642), Y(622), .14)
f.box("stone", 0, mid, Y(232), H, 0, .1)
f.box("iron", mid - .08, mid, 0, low, 0, .12)
# The red house: three rows of round arches under pointed brick ones.
cs = (581, 686, 789)
def arch(c, a, b):
    return f.opening(X(c), X(c + 27) - X(c), Y(b), Y(a), True, 6)
top = [arch(c, 378, 468) for c in cs]
mdl = [arch(c, 550, 645) for c in cs]
gnd = [f.opening(X(c), X(c + 29) - X(c), .25, Y(735), True, 6) for c in cs]
h.face(B, DEEP, low, top + mdl + gnd, s0=mid)
for w in top + mdl:
    h.win(w, B, 2, 1, -.25, None, "iron", False)
for i, w in enumerate(gnd):
    if i < 2:
        h.win(w, B, 2, 1, -.25, None, "iron", False, "clear")
    else:
        f.reveal(B, w, -.25, 0)
        f.relief("iron", w, -.25, -.25, "none")
for py, rows in ((352, top), (525, mdl), (708, gnd)):
    for c, w in zip(cs, rows):
        sp = w.bounds[3] - .55
        ring = s.LineString([(X(c - 42), sp), (X(c - 36), Y(py + 20)), (X(c), Y(py - 4)), (X(c + 36), Y(py + 20)), (X(c + 42), sp)])
        f.relief(R, ring.buffer(.09, cap_style="flat", join_style="mitre"), .03, .03, "none")
for py in (470, 652):
    f.box(R, mid, W, Y(py + 9), Y(py), 0, .09)
for py in (570,):
    for a, b in ((497, 553), (609, 659), (714, 760), (817, 885)):
        f.box(R, X(a), min(X(b), W), Y(py + 8), Y(py), 0, .05)
for c in (634, 741):
    o = s.Point(X(c), Y(700)).buffer(.3, quad_segs=2)
    f.relief("stone", o, 0, .06)
f.row(B, mid, W, .42, .22, Y(330), Y(305), 0, .12)
f.cornice(B, mid, W, Y(305), Y(272), .18)
f.railing("iron", X(135), X(482), 0, 1.35, .11, .3)
f.railing("iron", X(498), X(840), 0, 1.35, .11, .3)
h.goods(X(560), X(710), (1.5,), ("sash", "stone", "iron"), 5)
h.lights(X(560), X(710), 2.4, -.8, 2)
h.save()
