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
B, P, U, R = "brick", "stone:dim", "stucco:blue", "stucco:red"
h = Block("70", BASE | {"wood": (0x6a4c33, 0, .7), "lamp": (0xffc060, 0, .4), B: (0x453530, 0, .9), P: (0xa9a49a, 0, .8), U: (0x1f3480, 0, .6), R: (0xb3282c, 0, .6)}, [(35, 1800, 1099, 25)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(850)
h.body(B, head)
cx = [150, 512, 874, 1240, 1598]
rows = [(690, 795), (455, 572), (240, 362), (45, 162)]
ups = [[s.box(X(c - 120), Y(b), X(c + 120), Y(a)) for c in cx] for a, b in rows]
shop = [s.box(X(a), .05, X(b), Y(858)) for a, b in ((60, 250), (300, 590), (650, 975), (1032, 1362), (1412, 1735))]
h.face(B, DEEP, H, [w for r in ups for w in r] + shop)
for r in ups:
    for w in r:
        x0, y0, x1, y1 = w.bounds
        f.reveal(B, w, -.16, 0)
        f.relief("glass", w, -.16, -.16, "none")
        line(f, "sash", (x0, y1 - .06), (x1, y1 - .06), .12, -.12)
        for k in (1, 2):
            c = x0 + (x1 - x0) * k / 3
            line(f, "sash", (c, y0), (c, y1), .22, -.1)
        f.box(P, x0 - .1, x1 + .1, y1, y1 + .16, 0, .09, (3, 4, 5))
        line(f, P, (x0 - .05, y0 - .05), (x1 + .05, y0 - .05), .1, .02)
# Brick piers that stand forward between the bays.
for c in (331, 693, 1057, 1419, 1765):
    f.box(B, X(c - 28), X(min(c + 28, 1800)), Y(795), H, 0, .14)
h.parapet(B, H, P)
f.box(U, 0, W, Y(852), Y(797), 0, .12)
f.box("sash", X(1012), X(1360), Y(852), Y(788), .12, .14)
h.sign("TESCO", X(1035), X(1182), Y(838), Y(802), .145, R, .2)
h.sign("EXPRESS", X(1188), X(1340), Y(836), Y(806), .145, U, .17)
for a in (55, 280, 615, 1000, 1390, 1765):
    f.box(P, X(a - 27), min(X(a + 27), W), 0, Y(852), .02, .1)
for i, w in enumerate(shop):
    x0, _, x1, y1 = w.bounds
    if i == 3:
        h.win(w, P, 4, 1, -.14, None, "iron", False, "clear")
        f.box("iron", x0, x1, 2.55, 2.68, -.14, -.08)
        h.sign("TESCO", x0 + 1.5, x1 - 1.5, y1 - .01, y1, -.5) if False else None
    else:
        h.win(w, P, 2, 1, -.14, None, "iron", False, "clear")
        f.box(P, x0, x1, .05, .6, -.14, -.08, (4,))
        # Plain panels where the photo has posters.
        if i in (1, 2, 4):
            f.box("stone:dim", (x0 + x1) / 2, x1 - .1, .7, y1 - .6, -.14, -.12, (4,))
    h.goods(x0 + .3, x1 - .3, (.9, 1.6), (R, U, "sash"), 3)
f.box(U, X(1765), X(1778), Y(860), Y(765), .1, .15)
f.box(B, 0, .45, H - .35, 21.3, -3.1, -2.5, (0,))
f.box(B, W - .45, W, H - .35, 21.8, -3.1, -2.5, (0,))
h.save()
