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

B, P, C, K = "brick", "stucco", "stone", "sash:black"
h = Block("54", BASE | {B: (0x9a4a32, 0, .9), C: (0xdedbd0, 0, .8), P: (0xd8d8d4, 0, .85), K: (0x1e1f22, 0, .6),
                        "wood": (0x6e4428, 0, .7), "gold": (0xc89040, .2, .5)},
          [(97, 485, 800, 130), (152, 360, 800, 130)], 13.4)
H, head = 13.4, 3.2
h.body(B, head, floor="wood")
rows = [(185, 265), (340, 420), (490, 575)]
for i in (0, 1):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    xs = ((147, 228), (268, 360), (398, 476)) if i == 0 else ((181, 231), (259, 309))
    wins = [h.rect(a, b, *r) for r in rows for a, b in xs]
    h.face(B, Y(575), H, wins)
    for k, w in enumerate(wins):
        x0, y0, x1, y1 = w.bounds
        h.win(w, C, 2, 2, -.13, None)
        f.relief(C, w.buffer(.14, join_style="mitre").difference(w), .02, .03, "none")
        for j in range(2):
            y = y0 + .2 + j * (y1 - y0) / 2
            for a, b in ((x0 - .26, x0 - .14), (x1 + .14, x1 + .26)):
                f.relief(C, s.box(max(a, .01), y, min(b, W - .01), y + .24), .025, .025, "none")
        if k >= 2 * len(xs):
            f.relief(C, s.Polygon([(x0 - .25, y1 + .1), (x1 + .25, y1 + .1), (x1 + .25, y1 + .22), ((x0 + x1) / 2, y1 + .72), (x0 - .25, y1 + .22)]), .035, .06)
    for py in (278, 433):
        f.cornice(K, 0, W, Y(py), Y(py - 10), .08, ends=False)
    f.cornice(K, 0, W, H - .25, H + .05, .14, ends=False)
    h.parapet(B, H, K)
    if i == 0:
        shop = [s.box(X(108), .1, X(232), 2.8), s.box(X(240), .45, X(428), 2.8)]
        door = None
    else:
        shop = [s.box(X(250), .45, X(350), 2.8)]
        door = s.box(X(172), .05, X(235), 3.0)
    h.face(K, DEEP, 3.2, shop + ([door] if door else []), .02)
    for w in shop:
        h.shopwin(w, K, 3, K)
    if door:
        h.door(door, K, K, .5, -.2, False, K)
    f.box(P, 0, W, 3.2, Y(575), 0, .08, (4,))
    f.box(K, 0, W, Y(575), Y(570), 0, .12, (4,))
    if i == 0:
        h.sign("CAFE DE NATA", X(145), X(340), 3.6, 4.1, .095, K, .17)
        h.awning("slate", .05, W - .05, 3.15, 2.85, .65)
    else:
        h.sign("CAFE DE NATA", X(220), X(345), 3.65, 4.05, .095, K, .17)
    f.box("wood", 1.0, W - 1.0, .04, 1.05, -2.0, -1.5, (0, 4))
    h.goods(1.1, W - 1.1, (1.7,), ("sash", "gold", "wood"), 3)
h.chimneys(B, H)
h.save()
