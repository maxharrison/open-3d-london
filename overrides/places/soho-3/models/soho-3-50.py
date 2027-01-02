from block import *

seg = lambda x0, x1, y0, sp, rise, n=6: s.Polygon([(x0, y0), (x1, y0), *((x1 + (x0 - x1) * k / n, sp + rise * (1 - (2 * k / n - 1) ** 2)) for k in range(n + 1))])
ring = lambda w, t, low: w.buffer(t, join_style="mitre", mitre_limit=2).difference(w).intersection(s.box(-99, low, 99, 99))


def pane(f, w, wall, cols=1, rows=2, d=-.14, wood="sash", glass="glass", sill="stone", bar=.05, frame=.07):
    """A window of few triangles: a light plate with the panes laid on it."""
    x0, y0, x1, y1 = w.bounds
    if wall:
        f.reveal(wall, w, d, 0)
    f.relief(wood, w, d, d, "none")
    inner = w.buffer(-frame, join_style="mitre")
    a, b, c, e = inner.bounds
    for i in range(cols):
        for j in range(rows):
            p = s.box(a + (c - a) * i / cols + bar / 2 * (i > 0), b + (e - b) * j / rows + bar / 2 * (j > 0),
                      a + (c - a) * (i + 1) / cols - bar / 2 * (i < cols - 1), b + (e - b) * (j + 1) / rows - bar / 2 * (j < rows - 1))
            f.relief(glass, p.intersection(inner), d + .02, d + .02, "none")
    if sill:
        f.box(sill, x0 - .08, x1 + .08, y0 - .11, y0, -.02, .08, (0, 3, 4, 5))


B, R, GR, T, C = "brick", "brick:red", "green", "green:tile", "sash"
h = Block("50", BASE | {B: (0xb3a88c, 0, .9), R: (0x7b4a3c, 0, .9), GR: (0x86bda6, 0, .7), T: (0x2c5c3c, 0, .3), "green:board": (0x4f8a58, 0, .6),
                        "lamp": (0xffd080, 0, .4), "wood": (0x6e5038, 0, .7)}, [(73, 830, 760, 65), (160, 403, 737, 222)], 13.0)
H, head, BD = h.H, 3.75, "green:board"

def sign(word, x0, x1, h0, h1, d, name, thick):
    """Letters with fewer corners."""
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.07 * (h1 - h0)), d + .015, d + .015, "none")


h.sign = sign

h.body(B, head, floor="iron")
for i in (0, 1):
    h.use(i)
    f, X, W = h.f, h.X, h.W
    lo = lambda d: 0 if i == 0 else .12 - d     # the two fronts meet at the corner
    hi = lambda d: W - .12 + d if i == 0 else W
    bays = [(137, 235, R), (290, 392, R), (450, 552, R), (624, 722, B)] if i == 0 else [(207, 267, B), (307, 370, B)]
    ws = [(seg(X(a), X(b), y0, y1, .35, 5), col) for y0, y1 in ((5.35, 7.2), (9.05, 10.95)) for a, b, col in bays]
    h.face(B, head, H, [w for w, _ in ws], 0, lo(0), hi(0))
    for w, col in ws:
        x0, y0, x1, y1 = w.bounds
        pane(f, w, B, 2, 3, sill=GR)
        if col == R:
            f.relief(R, ring(w, .32, y1 - .75), .02, .02, "none")
        else:
            f.relief(R, ring(w, .34, y1 - .35).difference(w.buffer(.24, join_style="mitre", mitre_limit=2)), .04, .04, "none")
            c = (x0 + x1) / 2
            f.box(GR, c - .15, c + .15, y1 - .08, y1 + .5, 0, .12, (4,))
    # The red bands stop at the red arches of the alley.
    first = X(580) if i == 0 else lo(.05)
    for y, skip in ((8.9, False), (7.1, True), (10.9, True)):
        cuts = s.union_all([s.box(w.bounds[0] - .34, 0, w.bounds[2] + .34, 99) for w, _ in ws]) if skip else s.Polygon()
        for p in s.get_parts(s.box(first, y - .08, hi(.05), y + .08).difference(cuts)):
            f.box(R, p.bounds[0], p.bounds[2], y - .08, y + .08, 0, .05, (4,))
    f.box(R, lo(.03), hi(.03), 5.0, 5.2, 0, .03, (4,))
    f.box(R, lo(.06), hi(.06), 12.25, 12.55, 0, .06, (4,))
    for k in range(int(W / .55)):
        f.box(R, .2 + k * .55, .42 + k * .55, 12.55, 12.78, 0, .14, (1, 3, 4, 5))
    f.box(R, lo(.2), hi(.2), 12.78, H, 0, .2, (4,))
    # The name board under a black cornice.
    f.box("iron", lo(.22), hi(.22), 4.55, 4.95, 0, .22, (4,))
    f.box(BD, lo(.1), hi(.1), head - .05, 4.55, 0, .1, (4,))
h.parapet(R, H, "slate")
h.use(0)
h.parapet(R, H, "slate")
cut = (2.0, 1.15)   # the corner of the shop stands back behind an iron post
f, X, W = h.f, h.X, h.W
E0 = W - cut[0]
h.sign("LINA STORES LTD", X(418), X(708), 3.93, 4.36, .105, "iron", .17)
shop = [s.box(X(a), .55, X(b), head - .1) for a, b in ((162, 240), (252, 388), (440, 578))] + [s.box(X(592), .55, E0 - .08, head - .1)]
door = s.box(X(98), .05, X(148), head - .1)
h.face(T, DEEP, head, shop + [door, s.box(E0, .04, W, head)], 0, 0, W - .12)
h.door(door, T, GR, .6, frame=GR)
for w in shop:
    h.shopwin(w, T, 1, "iron")
    x0, _, x1, _ = w.bounds
    f.box(C, x0, x1, .55, 1.75, -.28, -.25, (0, 1, 3, 4, 5))
    for k in range(4):
        f.box(GR, x0 + (k + .3) * (x1 - x0) / 4, x0 + (k + .7) * (x1 - x0) / 4, .55, 1.75, -.25, -.24, (0, 1, 3, 4, 5))
f.box("iron", X(150), E0, 0, .5, 0, .03, (0, 4))
h.awning(C, .1, X(436), 3.72, 2.75, 1.6, .1, GR, 11)
h.awning(C, X(446), W - .1, 3.72, 2.75, 1.6, .1, GR, 11)
for p in (246, 415, 585):
    f.box("lamp", X(p) - .09, X(p) + .09, 2.2, 2.6, 0, .1, (4,))
h.goods(3, 11, (1.9, 2.4, 2.9), ("wood", "sash", "lamp", "green"), 5)
A = f.a + f.along * E0
h.use(1)
f, X, W = h.f, h.X, h.W
h.sign("LINA STORES LTD", X(197), X(343), 3.95, 4.33, .105, "iron", .17)
win = s.box(X(232), .65, X(373), head - .1)
h.face(T, DEEP, head, [win, s.box(0, .04, cut[1], head)], 0, .12)
h.shopwin(win, T, 1, "iron")
f.box("iron", X(215), W, 0, .6, 0, .03, (0, 4))
h.awning(C, X(215), X(375), 3.72, 2.6, 1.2, .12, GR, 11)
h.counter(1.9, 5.2, "sash", "wood", -1.5)
h.goods(1.9, 5.2, (1.7, 2.2, 2.7), ("wood", "sash", "lamp", "green"), 4)
h.lights(1.5, 5.5, 2.9, -.8, 3)
# The corner door.
g = Front(h.m, A, f.a + f.along * cut[1], inside=h.mid)
L = g.length
g.relief(T, s.box(0, DEEP, L, head), 0, 0, "none")
g.relief(GR, s.box(L / 2 - .5, .04, L / 2 + .5, 2.9), .03, .03, "none")
g.relief("glass", s.box(L / 2 - .36, .6, L / 2 + .36, 2.2), .05, .05, "none")
g.relief("glass", s.box(L / 2 - .44, 2.35, L / 2 + .44, 2.84), .05, .05, "none")
f.box("iron", .12, .28, 0, head, -.16, 0, (0, 1))
# Dormer on Brewer Street.
f.box(C, X(240), X(345), H - .3, H + .95, -3, -.7, (0, 2, 4))
for a, b in ((240, 292), (292, 345)):
    pane(f, s.box(X(a), H - .3, X(b), H + .95), None, 2, 1, -.7, sill=None, frame=.14)
f.box("slate", X(236), X(349), H + .95, H + 1.05, -3, -.6, (4,))
for a, b in (("wood", R), ("lamp", C), ("stone", C)):
    h.m.tris[b] += h.m.tris[a]
    h.m.tris[a] = []
h.save()
