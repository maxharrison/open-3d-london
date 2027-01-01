from block import *
G, D, K = "stucco", "wood:dark", "iron:black"
h = Block("101", BASE | {G: (0x8d9c85, 0, .88), "stucco:dim": (0x77866f, 0, .9), D: (0x3a241c, 0, .6), K: (0x18201c, .2, .6),
                         "sash:green": (0x1e4a3a, 0, .6), "gold": (0xb89050, .3, .4), "wood": (0x7a5030, 0, .7), "lamp": (0xffc060, 0, .4)},
          [(35, 905, 800, 22), (168, 535, 800, 150)])
H = h.H; head = h.use(1).Y(592); h.use(0); head = h.Y(568)
h.body(G, head, floor="wood")
f, X, Y, W = h.f, h.X, h.Y, h.W
# The narrow house on the left and the cafe house, on Greek Street.
nar = [h.wins([(122, 149), (224, 261)], 459, 555), h.wins([(124, 157), (229, 266)], 294, 369), h.wins([(130, 162), (236, 271)], 143, 206)]
wide = [h.wins([(383, 493), (683, 794)], 431, 549), h.wins([(392, 499), (688, 802)], 263, 343), h.wins([(397, 506), (694, 807)], 103, 172)]
d1 = s.box(X(80), .05, X(128), Y(668)); porch = s.box(X(185), .05, X(258), Y(637)); recess = s.box(X(323), .05, X(390), Y(630))
shop = [s.box(X(440), .1, X(545), Y(645)), s.box(X(665), .1, X(800), Y(655))]
nw = [w for r in nar for w in r]; ww = [w for r in wide for w in r]
h.face(G, head, H, nw + ww)
h.face(G, DEEP, head, [d1, porch, recess, s.box(X(392), 0, W, 9)] + [])
h.face(D, DEEP, head, shop + [s.box(0, -9, X(392), 9)], .01)
for w in nw:
    h.win(w, G, 2, 4, -.14, None)
    h.lintel("sash", w, .24, .07, .1)
for w in ww:
    x0, y0, x1, y1 = w.bounds
    f.relief("sash", s.box(x0 - .1, y0 - .12, x1 + .1, y0), .04, .04, "none")
    h.win(w, G, 6, 4, -.16, None)
    for t in (.22, .78):
        c = x0 + (x1 - x0) * t
        f.relief("sash", s.box(c - .05, y0, c + .05, y1), -.13, -.13, "none")
h.band("sash", 240, .2, .1, 0, X(318))
f.cornice("sash", 0, X(330), Y(90), Y(62), .14, ends=False)
f.box(G, 0, X(330), H - .3, H + .55, -.45, 0)
h.parapet(G, H, K)
f.reveal(G, d1, -.15, 0); f.relief("stucco:dim", d1, -.15, -.15, "none")
for shape in (porch, recess):
    x0, _, x1, y1 = shape.bounds
    f.reveal("stucco:dim", shape, -.9, 0)
    f.relief("stucco:dim", shape, -.9, -.9, "none")
    f.relief(D if shape is recess else K, s.box(x0 + .15, .15, x1 - .15, y1 - .5), -.88, -.88, "none")
for a in (168, 258):
    f.box("sash", X(a), X(a + 17), 0, Y(637), 0, .08, (4,))
f.box("sash", X(160), X(285), Y(637), Y(622), 0, .12, (4,))
f.box(D, X(392), W, Y(585), Y(560), 0, .14)
f.box(K, X(392), W, Y(560), Y(552), 0, .15)
x0, _, x1, y1 = shop[0].bounds
h.shopwin(shop[0], D, 2, D)
for r, n in ((.62, 8),):
    c = s.Point((x0 + x1) / 2, y1 - .8).buffer(r, quad_segs=n // 4)
    f.relief("gold", c.difference(c.buffer(-.05)).intersection(shop[0]), -.14, -.12, "none")
    break
x0, _, x1, y1 = shop[1].bounds
f.reveal(D, shop[1], -.25, 0)
h.shopwin(shop[1], D, 3, D)
for a in (405, 590):
    f.box("gold", X(a) - .08, X(a) + .08, Y(668), Y(652), .02, .14)
f.box("sash", X(860), X(912), Y(557), Y(528), 0, .04)
f.box("wood", X(450), X(540), .04, 1.05, -1.9, -1.4, (0,))
f.box("wood", X(690), X(780), .04, 1.05, -1.9, -1.4, (0,))
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
x3 = [(215, 257), (372, 418), (508, 533)]
rows = [h.wins(x3, 491, 581), h.wins(x3, 345, 424), h.wins(x3, 212, 288)]
blind = [h.rect(291, 336, a, b) for a, b in ((486, 583), (343, 422), (212, 282))]
shop = [s.box(X(245), .1, X(320), Y(640)), s.box(X(338), .1, X(430), Y(655)), s.box(X(470), .1, W - .12, Y(650))]
ww = [w for r in rows for w in r]
h.face(G, Y(592), H, ww)
h.face(D, DEEP, Y(592), shop)
for w in ww:
    h.win(w, G, 2, 2, -.14, None)
    f.relief("sash", s.box(w.bounds[0] - .07, w.bounds[1] - .1, w.bounds[2] + .07, w.bounds[1]), .03, .03, "none")
for w in blind:
    f.relief("stucco:dim", w, .01, .01, "none")
h.parapet(G, H, K)
f.box("sash:green", 0, W, Y(608), Y(590), 0, .14)
h.sign("CAFE BOHEME", X(262), X(420), Y(598) - .1, Y(598) + .1, .142, "sash", .16)
for w in shop:
    h.shopwin(w, D, 3, D)
f.box("sash", X(292), X(336), Y(562), Y(540), 0, .03)
f.beam("sash:green", (X(458), Y(580)), (X(465), H - .4), .08, .08, .06)
h.use(0)
f.box(G, 0, .45, H - .35, 15.3, -6.5, -5.5, (0,))
h.save()
