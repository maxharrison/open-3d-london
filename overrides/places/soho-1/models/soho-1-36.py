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

B, C, K, U, R = "brick", "stone", "sash:black", "sash:blue", "sash:red"
h = Block("36", BASE | {B: (0x8c503a, 0, .9), C: (0xd6d0c2, 0, .8), K: (0x1b1c1e, 0, .6), U: (0x1d3fa0, 0, .7), R: (0xb02c30, 0, .7),
                        "gold": (0xd8b262, .3, .4), "wood": (0x5a3c28, 0, .7)}, [(207, 516, 600, 128)], 12.8)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 3.0
h.body(B, head, floor="wood", cap=0)
rows = [((175, 213), ((239, 257), (286, 314), (340, 369), (395, 423), (458, 476))),
        ((256, 301), ((239, 257), (286, 315), (342, 371), (397, 427), (460, 479))),
        ((345, 412), ((236, 263), (289, 319), (342, 373), (398, 430), (457, 488)))]
wins = [h.rect(a, b, *r) for r, xs in rows for a, b in xs]
h.face(B, Y(420), H, wins)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 2, 2, -.13, None)
    f.box(C, x0 - .06, x1 + .06, y0 - .1, y0, -.02, .07, (4,))
    f.relief(C, s.box((x0 + x1) / 2 - .1, y1, (x0 + x1) / 2 + .1, y1 + .3), .012, .012, "none")
h.band(C, 213, .25, .07)
f.cornice(C, 0, W, Y(150), Y(130), .25, ends=False)
h.parapet(B, H, C)
for a in (245, 300, 355, 410, 462):
    f.box(C, X(a), X(a + 22), H, H + .3, -.4, 0)
for a in (208, 502):
    f.box(B, X(a), X(a + 13), H, H + .8, -.5, 0)
shop = [h.rect(a, b, 480, 585) for a, b in ((232, 268), (278, 330), (338, 390), (398, 452), (462, 494))]
h.face(K, DEEP, Y(420), shop, .02)
for i, w in enumerate(shop):
    if i in (0, 4):
        h.door(w, K, "wood", .4, -.2, True, K)
    else:
        h.shopwin(w, K, 2, K)
f.box(K, 0, W, Y(450), Y(420), .02, .12, (4,))
h.sign("THE FRENCH HOUSE", X(270), X(448), Y(445), Y(427), .135, "gold", .17)
for a in (218, 450):
    f.box(R, X(a), X(a + 10), Y(446), Y(427), .12, .135, (4,))
    f.box("sash", X(a + 10), X(a + 20), Y(446), Y(427), .12, .135, (4,))
    f.box(U, X(a + 20), X(a + 30), Y(446), Y(427), .12, .135, (4,))
h.awning(U, .02, W - .02, Y(455), Y(470), .5, .3)
# Flag poles with plain cloths.
for a, b, cols in ((262, 235, (U, R)), (318, 300, (U, "sash", R)), (388, 365, (R, U)), (482, 458, (U, "sash", R))):
    p, q = (X(a), Y(415)), (X(a + 8), Y(278))
    f.beam("iron", p, q, .06, .06, .14)
    for k, c in enumerate(cols):
        u, v = b + k * 45 / len(cols) - 18, b + (k + 1) * 45 / len(cols) - 18
        f.relief(c, s.Polygon([(X(u), Y(385 - k * 6)), (X(v), Y(379 - k * 6)), (X(v + 22), Y(320 - k * 6)), (X(u + 22), Y(330 - k * 6))]), .14, .14, "none")
f.beam("iron", (W - .1, Y(355)), (W - .1, Y(420)), .05, .05, .1)
f.box(U, W - .16, W - .08, Y(425), Y(365), .02, .15)
h.table(X(360), -.9)
h.counter(1.2, W - 1.2, "wood", K)
h.goods(1.0, W - 1.0, (1.5, 2.0), ("sash", R, "gold", "wood"), 4)
h.lights(.5, W - .5, 2.5, -.8, 3, "sash")
h.prism("slate", h.slab(.3, 60), H - .4, H - .31)
h.save()
