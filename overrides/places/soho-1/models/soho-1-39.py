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

P, G, K, C = "stucco", "sash:green", "sash:dark", "stone"
h = Block("39", BASE | {P: (0xe4e4de, 0, .85), G: (0x17382e, 0, .6), K: (0x33302e, 0, .6), "gold": (0xd09a5c, .3, .4),
                        "green": (0x4c7a3a, 0, .8), "red": (0xb8403a, 0, .8), "wood": (0x5a3826, 0, .7)},
          [(95, 505, 900, 330)], 11.7)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 3.3
h.body(P, head, floor="wood")
wins = [h.rect(a, b, *r) for r in ((375, 437), (494, 556)) for a, b in ((155, 213), (346, 406))]
bays = [h.rect(a, b, 603, 657) for a, b in ((142, 232), (330, 418))]
h.face(P, Y(675), H, wins + bays)
for w in wins:
    h.win(w, P, 4, 3, -.08, K, K, False)
    f.surround(K, w, .06, 0, .03, False)
for w in bays:
    x0, y0, x1, y1 = w.bounds
    h.win(w, K, 5, 3, -.05, None, K, False)
    f.box(K, x0 - .1, x1 + .1, y1, y1 + .14, 0, .14, (4,))
    for c in (x0, x0 + .45, x1 - .45, x1):
        f.box(K, c - .06, c + .06, y0, y1, -.04, .13, (4,))
h.band(P, 590, .18, .1)
# Gable, its window and hood.
g = s.Polygon([(X(160), H), (X(440), H), (X(440), Y(295)), (X(360), Y(262)), (X(280), Y(162)), (X(197), Y(270)), (X(160), Y(300))])
gw = s.Polygon([(X(227), Y(325)), (X(333), Y(325)), (X(333), Y(283)), (X(303), Y(283)), (X(296), Y(262)), (X(280), Y(256)), (X(264), Y(262)), (X(255), Y(283)), (X(227), Y(283))])
f.relief(P, g.difference(gw), 0, 0, "none")
f.relief(P, g, -.6, 0, "all", False)
h.win(gw, P, 4, 2, -.1, None, K, False)
f.box(K, X(216), X(256), Y(280), Y(258), 0, .15)
f.box(K, X(305), X(345), Y(280), Y(258), 0, .15)
f.gable(K, X(248), X(313), Y(250), .45, 0, .14, True)
h.prism("slate", h.slab(.6, 8.0), H - .35, 13.6)
for a, b in ((75, 172), (388, 478)):
    f.box(K, max(X(a), 0), min(X(b), W), Y(350), Y(327), 0, .4)
for a in (108, 462):
    f.box("sash", X(a), X(a + 8), Y(650), Y(345), 0, .1)
# The plain plaque.
f.box("gold", X(248), X(312), Y(567), Y(458), 0, .03)
f.box(K, X(252), X(308), Y(563), Y(462), .03, .05, (4,))
h.sign("GOLDEN", X(254), X(306), Y(500), Y(484), .052, "gold", .16)
h.sign("LION", X(260), X(300), Y(528), Y(512), .052, "gold", .16)
# Flowers over the board.
f.box(K, 0, W, Y(675), Y(664), 0, .14)
for k in range(9):
    f.bump("green" if k % 3 else "red", (k + .5) * W / 9, Y(658), .36, .08, .07, 4)
shop = [h.rect(a, b, y0, 870) for a, b, y0 in ((101, 126, 755), (145, 203, 765), (216, 322, 765), (342, 408, 765))]
door = h.rect(440, 478, 757, 898)
h.face(G, DEEP, Y(675), shop + [door], .02)
for w in shop:
    h.shopwin(w, G, 3, G)
h.door(door, G, K, .3, -.2, False, G)
f.box(G, 0, W, Y(722), Y(678), .02, .11, (4,))
h.sign("THE GOLDEN LION", X(172), X(388), Y(714), Y(690), .125, "gold", .17)
h.sign("NO 51", X(103), X(148), Y(713), Y(695), .125, "gold", .16)
f.cornice(G, 0, W, Y(733), Y(724), .14, ends=False)
for a in (96, 128, 208, 328, 428, 492):
    f.box(G, X(a), min(X(a + 10), W), 0, Y(724), .02, .1, (4,))
f.box("wood", 1.2, 6.5, .04, 1.05, -1.9, -1.4, (0, 4))
h.goods(1.2, 6.8, (1.6, 2.1), ("sash", "red", "gold", "green"), 4)
h.table(X(170), -.8)
h.lights(.5, W - .5, 2.8, -.8, 3, "sash")
h.keep = ("gold", "sash:green")
h.save()
