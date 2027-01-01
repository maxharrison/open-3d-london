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

B, C, G, U = "brick", "stone", "sash:green", "sash:blue"
h = Block("32", BASE | {B: (0x884c3a, 0, .9), C: (0xd9d0bd, 0, .8), G: (0x44604f, 0, .7), U: (0x25719a, 0, .6),
                        "wood": (0x9a7650, 0, .7)}, [(213, 663, 870, 319), (178, 618, 895, 240)], 13.1)
H, head = 13.1, 3.5
h.body(B, head, floor="wood")
rows = [(4.5, 6.2), (7.4, 9.1), (10.5, 11.9)]
for i in (0, 1):
    h.use(i)
    f, X, W = h.f, h.X, h.W
    if i == 0:
        wins = [s.box(X(a), y0, X(b), y1) for y0, y1 in rows for a, b in ((263, 300), (330, 369), (398, 436), (470, 508))]
        wins += [s.box(X(572), y0, X(603), y1) for y0, y1 in ((5.5, 7.1), (8.3, 9.9), (11.2, 12.1))]
        shop = [s.box(X(238), .05, X(257), 2.9), s.box(X(278), .7, X(468), 2.9)]
        door = s.box(X(564), .1, X(620), 3.0)
        quoins = [(213, 238), (536, 560), (634, 663)]
        green = (213, 548)
    else:
        wins = [s.box(X(a), y0, X(b), y1) for y0, y1 in rows for a, b in ((262, 320), (365, 413), (458, 516))]
        shop = [s.box(X(228), .7, X(528), 3.0)]
        door = None
        quoins = [(178, 214), (562, 606)]
        green = (202, 618)
    h.face(B, 4.1, H, wins)
    for w in wins:
        x0, y0, x1, y1 = w.bounds
        h.win(w, B, 2, 2, -.12, None)
        f.box(C, x0 - .08, x1 + .08, y0 - .12, y0, -.02, .08, (4,))
        f.relief(C, s.box((x0 + x1) / 2 - .11, y1, (x0 + x1) / 2 + .11, y1 + .36), .012, .012, "none")
    for a, b in quoins:
        for k in range(9):
            y = 4.3 + k * .93
            f.relief(C, s.box(max(X(a), 0), y, min(X(b), W), y + .34), .02, .02, "none")
    f.cornice(C, 0, W, 9.75, 10.0, .12, ends=False)
    f.cornice(C, 0, W, 12.55, H, .4, ends=False)
    holes = shop + ([door] if door else [])
    h.face(G, DEEP, 4.1, holes, .02)
    f.box(G, X(green[0]) if i else 0, X(green[1]), 3.9, 4.15, 0, .12, (4,))
    for w in shop:
        if w.bounds[2] - w.bounds[0] < 1:
            h.door(w, G, G, .4, -.2, True, G)
        else:
            h.shopwin(w, G, 3, G)
    if i == 0:
        f.box(U, X(548), W, 0, 4.1, .02, .06, (4,))
        f.box(U, X(548), W, 3.6, 4.1, .06, .13, (4,))
        f.relief(U, door, .075, .075, "none")
        for a, b in ((.15, 1.2), (1.4, 2.2)):
            x0, _, x1, _ = door.bounds
            f.box(U, x0 + .15, x1 - .15, a, b, .075, .1, (4,))
        h.sign("WASABI", X(240), X(318), 3.15, 3.8, .04, "sash", .16)
        f.box("stone", X(578), X(614), 4.6, 5.1, 0, .03)
        f.gable(C, X(545), W, 13.1, 1.1, -.4, .25)
    else:
        h.sign("WASABI", X(265), X(385), 3.2, 3.95, .04, "sash", .16)
    f.box("wood", 1.2, W - 1.8, .04, 1.05, -1.9, -1.4, (0, 4))
    h.goods(1.2, W - 1.6, (1.7,), ("sash", "wood", G), 3)
# Slate roof with dormers.
h.prism("slate", h.plan.buffer(-.75, join_style="mitre"), H - .35, 15.3)
for i in (0, 1):
    h.use(i)
    f, X = h.f, h.X
    for a, b in (((265, 301), (328, 366), (395, 432), (462, 500)) if i == 0 else ((262, 320), (365, 413), (458, 516))):
        x0, x1 = X(a), X(b)
        f.box("slate", x0 - .12, x1 + .12, H, 14.7, -.9, -.3)
        f.relief("glass", s.box(x0, 13.3, x1, 14.5), -.28, -.28, "none")
        f.relief("sash", s.box(x0, 13.3, x1, 14.5).difference(s.box(x0 + .08, 13.38, x1 - .08, 14.42)), -.26, -.26, "none")
        f.box("sash", x0, x1, 13.88, 13.94, -.28, -.25, (4,))
h.save()
