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

B, P, R, G = "brick", "stucco", "stone:relief", "sash:green"
h = Block("30", BASE | {B: (0x5c3b32, 0, .9), P: (0xd6d4cf, 0, .85), R: (0xb3ab9a, 0, .8), G: (0x7fa630, 0, .6),
                        "sash:orange": (0xe8632a, 0, .6), "wood": (0x8a6a48, 0, .7)},
          [(185, 1208, 850, 185), (35, 955, 850, 185)], 13.3)
H, head = 13.3, 3.5
h.body(B, head, inner="in", floor="wood")
rows = [(4.75, 6.0), (7.5, 8.9), (10.3, 11.7)]
for i in (0, 1):
    h.use(i)
    f, X, W = h.f, h.X, h.W
    if i == 0:
        cols = [(215, 300, 0, 0), (428, 515, 378, 425), (575, 620, 0, 0), (677, 727, 0, 0), (793, 895, 897, 943), (1003, 1113, 0, 0)]
        shop = [s.box(X(205), .1, X(390), 3.0), s.box(X(405), .1, X(640), 2.9), s.box(X(665), .3, X(940), 3.0), s.box(X(963), .1, X(1180), 3.0)]
    else:
        cols = [(48, 170, 0, 0), (325, 443, 264, 322), (520, 640, 643, 695), (785, 930, 0, 0)]
        shop = [s.box(X(40), .35, X(282), 3.1), s.box(X(322), .05, X(436), 4.2), s.box(X(510), .35, X(895), 3.1)]
    wins, holes = [], []
    for y0, y1 in rows:
        for a, b, c, d in cols:
            w = s.box(X(a), y0, X(b), y1)
            wins.append(w)
            if c:
                p = s.box(X(c), y0, X(d), y1)
                holes.append(p)
                f.relief(R, p, .008, .008, "none")
                f.relief(P, s.box(*p.buffer(-.18).bounds), .016, .016, "none")
    upper = s.union_all(wins + holes)
    h.face(B, 4.4, H, wins + holes)
    for w in wins:
        x0, y0, x1, y1 = w.bounds
        f.relief("sash", w, .008, .008, "none")
        c = (x0 + x1) / 2
        for a, b in ((x0 + .07, c - .03), (c + .03, x1 - .07)):
            f.relief("glass", s.box(a, y0 + .07, b, y1 - .07), .016, .016, "none")
    for y0, y1 in rows:
        f.box(B, 0, W, y1 + .02, y1 + .14, 0, .035, (4,))
    f.box("stone", 0, W, H - .06, H + .07, -.4, .05, (4,))
    f.box("slate", 0, W, 4.2, 4.5, 0, .13, (4,))
    h.face(P, 0, 4.4, shop, .02)
    if i == 0:
        f.box("sash", X(398), X(645), 3.15, 4.15, 0, .05, (4,))
        h.sign("AMORINO", X(445), X(630), 3.45, 3.95, .06, "iron")
        f.box("iron", X(650), X(950), 3.05, 4.2, 0, .05, (4,))
        h.sign("MAOZ", X(720), X(870), 3.4, 3.95, .06, "sash:orange", .22)
        h.sign("LIFE FOUR CUTS", X(975), X(1185), 3.45, 3.8, .04, "sash:orange")
        f.box("sash", X(200), X(385), 2.9, 3.15, 0, .14, (4,))
        h.awning("sash", X(402), X(640), 3.1, 2.7, .6)
        h.shopwin(shop[2], G, 2, G)
        for w in (shop[0], shop[1], shop[3]):
            h.shopwin(w, P, 2, "iron" if w is not shop[3] else "sash")
        for c, col in ((520, "stone"), (800, G)):
            f.box(col, X(c) - 1, X(c) + 1, .04, 1.05, -1.9, -1.4, (0, 4))
    else:
        h.sign("SANDWICH UPRISING", X(515), X(745), 3.55, 3.8, .04, "iron")
        h.shopwin(shop[0], P, 1, "iron")
        h.shopwin(shop[2], P, 2, "iron")
        h.door(shop[1], "iron", "iron", 0, -.2, False, "iron", "sash")
        h.sign("DEAN ST", X(340), X(428), 3.6, 3.82, -.17)
        h.sign("STUDIOS", X(340), X(428), 3.25, 3.47, -.17)
# The corner between the two streets.
o = h.j["origin"]
g = Front(h.m, (529716.48 - o[0], 180975.44 - o[1]), (529718.11 - o[0], 180975.12 - o[1]), inside=h.mid)
g.box(B, 0, g.length, 4.4, H, -.4, 0)
g.box(P, 0, g.length, -1.5, 4.4, -.4, .01)
for y0, y1 in rows:
    g.relief("glass", s.box(.1, y0, g.length - .1, y1), .008, .008, "none")
# The set back top storey and its flat roof.
core = h.plan.buffer(-1.3, join_style="mitre")
h.prism("glass", core, H - .35, 14.6, "slate")
h.prism("stone", h.plan.buffer(-.7, join_style="mitre"), 14.6, 14.9, "slate")
for i in (0, 1):
    h.use(i)
h.save()
