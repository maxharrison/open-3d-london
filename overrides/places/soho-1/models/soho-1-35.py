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


Front.box = lean
Block.win = win

P, D = "stucco", "stone:trim"
h = Block("35", BASE | {P: (0xd3d2ca, 0, .85), D: (0xc2c0b6, 0, .8), "gold": (0xf0c860, .2, .4), "wood": (0x7a5434, 0, .7), "brick": (0x6c5448, 0, .9)}, [(164, 398, 1000, 148)], 17.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 3.6
h.body(P, head, floor="wood")
rows = [(240, 338), (428, 528), (617, 742)]
wins = [h.rect(a, b, *r) for r in rows for a, b in ((197, 258), (305, 365))]
h.face(P, Y(790), H, wins)
for i, w in enumerate(wins):
    x0, y0, x1, y1 = w.bounds
    h.win(w, P, 3, 4, -.15, D if i < 4 else None)
    if i >= 2:
        f.surround(D, w, .18, 0, .05, False)
    if i >= 4:
        h.hood(D, w)
for a, b in ((180, 273), (288, 383)):
    f.box("iron", X(a), X(b), Y(752), Y(746), 0, .14)
    f.railing("iron", X(a), X(b), Y(750), Y(692), .11, .13)
h.band(D, 190, .16, .1)
h.band(D, 560, .14, .07)
h.band(D, 770, .22, .1)
f.cornice(D, 0, W, H - .15, H + .05, .14, ends=False)
x0, x1 = X(201), X(366)
t = np.linspace(0, 1, 9)
arch = s.Polygon([(x0, .05), (x1, .05)] + [(x1 - (x1 - x0) * q, Y(840) + .75 * (1 - (2 * q - 1) ** 2)) for q in t])
h.face(P, DEEP, Y(790), [arch], .02)
h.shopwin(arch, P, 4, "iron")
f.box("iron", x0 + .1, x1 - .1, Y(858), Y(829), -.15, -.1, (4,))
h.sign("ST ANNE'S CHURCH", x0 + .15, x1 - .15, Y(853), Y(834), -.095, "gold", .15)
f.relief(D, arch.buffer(.22, join_style="mitre").difference(arch).intersection(s.box(0, Y(840), W, 99)), .035, .05, "none")
for k in range(1, 7):
    for a, b in ((0, x0 - .25), (x1 + .25, W)):
        f.box(D, a, b, k * .5, k * .5 + .03, .02, .03, (4,))
f.box("iron", X(170), X(192), Y(922), Y(866), .02, .06)
f.box("sash", X(173), X(189), Y(918), Y(870), .06, .07, (4,))
f.box("iron", X(167), X(184), Y(842), Y(784), 0, .14)
f.box("stone", X(372), X(392), Y(915), Y(890), .02, .05)
h.table(X(240), -1.2)
h.goods(.6, W - .6, (1.5,), ("sash", "wood", "brick"), 6)
h.lights(.4, W - .4, 3.1, -.8, 3, "gold")
# Mansard with two dormers.
for a, b in ((205, 265), (305, 368)):
    x0, x1 = X(a), X(b)
    f.box("sash", x0, x1, H, Y(90), -.8, -.2)
    w = s.box(x0 + .14, H + .12, x1 - .14, Y(100))
    f.relief("glass", w, -.19, -.19, "none")
    f.box("sash", (x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, H + .12, Y(100), -.19, -.17, (4,))
    f.box("sash", x0 + .14, x1 - .14, H + .6, H + .66, -.19, -.17, (4,))
    f.box("slate", x0 - .08, x1 + .08, Y(90), Y(84), -.9, -.12)
h.prism("slate", h.slab(.85, 5), H - .35, 18.1)
h.chimneys("brick", H)
h.save()
