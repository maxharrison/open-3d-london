from block import *
P, D, B, A, T = "stucco", "iron:frame", "brick", "sash:orange", "sash:teal"
h = Block("73", BASE | {"wood": (0x6a4c33, 0, .7), "lamp": (0xffc060, 0, .4), P: (0xd9dcd6, 0, .85), D: (0x2c3634, .1, .5), B: (0x7a6253, 0, .9), A: (0xb9542e, 0, .7), T: (0x27625f, 0, .6),
                        "stone:shade": (0xa9aca4, 0, .8)}, [(60, 520, 1099, 0)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(880)
h.body(P, head)
bays = [(122, 193), (230, 358), (392, 466)]
rows = [(655, 800), (455, 585), (260, 383), (65, 185)]
ups = [h.wins(bays, *r) for r in rows]
shop = s.box(X(97), .45, X(345), Y(992))
door = s.box(X(389), .05, X(472), Y(936))
h.face(P, Y(805), H, [w for r in ups for w in r])
h.face(B, DEEP, Y(805), [shop, door])
for r in ups:
    for i, w in enumerate(r):
        x0, y0, x1, y1 = w.bounds
        f.reveal(P, w, -.14, 0)
        f.relief("glass", w, -.14, -.14, "none")
        f.relief(D, w.difference(w.buffer(-.05, join_style="mitre")), -.14, -.11, "none")
        for k in range(1, 3 if i == 1 else 2):
            c = x0 + (x1 - x0) * k / (3 if i == 1 else 2)
            line(f, D, (c, y0), (c, y1), .05, -.11)
        line(f, D, (x0, y1 - (y1 - y0) * .3), (x1, y1 - (y1 - y0) * .3), .05, -.11)
        line(f, D, (x0, y1 - (y1 - y0) * .15), (x1, y1 - (y1 - y0) * .15), .025, -.11)
        f.box(P, x0 - .06, x1 + .06, y0 - .12, y0, 0, .08, (4,))
        f.box(P, x0 - .04, x1 + .04, y1 + .02, y1 + .12, 0, .06, (4,))
# Piers, wavy panels and diamonds.
for a, b in ((60, 100), (200, 222), (368, 388), (486, 520)):
    f.box(P, X(a), min(X(b), W), Y(805), H, 0, .1)
for py in (215, 415):
    for a, b in bays:
        for k in range(3):
            n = 6
            pts = [(X(a) + (X(b) - X(a)) * j / n, Y(py + k * 15) + (.05 if j % 2 else -.03)) for j in range(n + 1)]
            f.relief("stone:shade", s.LineString(pts).buffer(.035, cap_style="flat", join_style="mitre"), .02, .02, "none")
for c in (157, 430):
    f.relief("stone:shade", s.Polygon([(X(c), Y(595)), (X(c + 16), Y(620)), (X(c), Y(645)), (X(c - 16), Y(620))]), .03, .03, "none")
f.box(P, X(250), X(338), Y(630), Y(600), 0, .06)
h.parapet(P, H, P)
h.keep = (A,)
f.cornice("stone:shade", 0, W, Y(810), Y(797), .14, ends=False)
h.shopwin(shop, B, 3, D)
f.box("iron", X(97), X(356), Y(940), Y(880), 0, .1)
h.sign("PIERRE VICTOIRE", X(105), X(350), Y(928), Y(900), .105, P)
h.awning(A, 0, X(352), Y(938), Y(972), .7, .3)
h.door(door, B, T, .0, -.3, True, T)
f.box(T, X(384), X(483), Y(936), Y(888), 0, .14)
h.sign("5", X(418), X(448), Y(924), Y(900), .145)
for a in (150, 265):
    h.cafe(X(a), -.8, "iron")
h.lights(X(100), X(340), 2.1, -.7, 3, "in")
h.save()
