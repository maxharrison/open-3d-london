from more_r3 import *

T, C = "sash:timber", "stucco"
H = 11.6
h = K("102", BASE | {T: (0x25262a, 0, .6), C: (0xe9e8e6, 0, .85), "gold": (0xd2a040, .2, .4), "wood": (0x5a3a26, 0, .7), "green": (0x4a7a34, 0, .8),
                     "lamp": (0xffb850, 0, .4), "sash": (0xd8cfb8, 0, .6)}, [(150, 575, 800, 235), (163, 380, 800, 175), (0, 5.28, 0, -H)], H)
head, top, jet = 3.35, 4.15, 9.35
h.body(C, head)
h.prism(T, h.plan, H - .2, H - .02)
F = ((4.8, 6.2), (7.1, 8.75), (9.95, 11.25))
long = ((4.3, 6.2), (7.15, 7.85), (7.97, 8.75), (10.0, 10.55), (10.67, 11.28))
short = ((6.38, 6.98), (8.9, 9.22))
views = ([(165, 183), (187, 203), (207, 231), (301, 318), (322, 340), (345, 363), (367, 388), (460, 477), (482, 500), (505, 523), (533, 551)], [(240, 295), (395, 452)]), \
        ([(176, 187), (192, 207), (211, 226), (306, 320), (325, 340), (345, 362)], [(234, 298)])
shops = (([h.rect(195, 338, 672, 765), h.rect(405, 505, 645, 712)], h.rect(350, 394, 655, 798)), None)
for i in (0, 1):
    f, X, Y, W = h.use(i).f, h.X, h.Y, h.W
    cols, across = views[i]
    wins = [s.box(X(a), p, X(b), q) for a, b in across for p, q in F]
    h.face(T, top, H, wins)
    h.glaze(wins, T, 3, 2, None, wood=T)
    span = [q for a, b in across for q in ((a + 1, (a + b) / 2 - 2), ((a + b) / 2 + 2, b - 1))]
    h.flat(C, [s.box(X(a), p, X(b), q) for a, b in cols for p, q in long + short], .025)
    h.flat(C, [s.box(X(a), p, X(b), q) for a, b in span for p, q in short], .025)
    for w in wins:
        f.box(T, w.bounds[0] - .09, w.bounds[2] + .09, w.bounds[1] - .12, w.bounds[1], 0, .1, (4,))
    for p, q, r in (((231, 205, -1), (462, 500, 1)) if i == 0 else ((228, 190, -1), (303, 345, 1))):
        line(f, T, (X(p), 6.15), (X(q), 4.5), .15, .035)
    # The moulded ledge under the top floor.
    h.slope(T, 0, W, 9.95, 9.6, .45, .22)
    h.band(T, Y.__self__.y0 - 11.42 / h.ky, .2, .12)
    # Gables with slanting boards.
    for a, b in (((0, X(345)), (X(345), W)) if i == 0 else ((.0, W),)):
        rise, c, half = 3.1, (a + b) / 2, (b - a) / 2
        h.roofgable(T, a, b, H, rise, -5 if i == 0 else -4, T, .22, .34, .5, eaves=0)
        tri = s.Polygon([(a + .55, H + .12), (b - .55, H + .12), (c, H + rise - .62)])
        h.flat(C, [tri], .025)
        h.flat(T, [s.box(c - .07, H, c + .07, H + rise - .4)], .04)
        for sgn in (-1, 1):
            for k in range(5):
                q = H + .35 + k * .5
                bar = s.LineString([(c, q), (c + sgn * 3, q - 2.4)]).buffer(.07, cap_style="flat").intersection(tri)
                h.flat(T, [bar] if not bar.is_empty else [], .035)
    # The black pub front with its long board.
    if i == 0:
        shop, doors = [h.rect(195, 338, 655, 765), h.rect(405, 505, 645, 712)], [h.rect(350, 394, 655, 798)]
    else:
        shop, doors = [s.box(X(212), .95, X(312), 2.95)], [s.box(X(170), .05, X(204), 2.95)]
    h.face(T, DEEP, top, shop + doors)
    f.box(T, 0, W, head, top - .1, 0, .1, (4,))
    f.box(T, 0, W, top - .1, top + .08, 0, .15, (4,))
    f.box("gold", 0, W, head + .02, head + .06, .1, .115, (4,))
    h.sign("THE THREE GREYHOUNDS", .15 if i else X(238), W - .62 if i else X(480), head + .14, head + .56, .1, "gold", .18)
    for w in shop:
        h.win(w, T, 4, 2, -.14, None, "sash", False, "clear")
        x0, x1 = w.bounds[0], w.bounds[2]
        for k in range(4):
            f.relief("wood", s.box(x0 + (k + .08) * (x1 - x0) / 4, .2, x0 + (k + .92) * (x1 - x0) / 4, w.bounds[1] - .15), .02, .02, "none")
    for d in doors:
        h.door(d, T, "wood", .4, -.2, True, T)
    n = 11 if i == 0 else 6
    for k in range(n):
        c = W * (k + .6) / (n + .2)
        f.lathe("green", c, .1, [(.2, top + .08), (.22, top + .35), (.03, top + .85)], 4)
    for c in ((X(365), W - .15) if i == 0 else (.2, W - .2)):
        f.lathe("lamp", c, .12, [(.07, 3.95), (.13, 4.35), (.02, 4.55)], 4)
h.use(0)
h.awning(T, h.X(185), h.X(342), 3.25, 2.75, .9, .2)
h.counter(1.2, 4.0, "wood", "wood")
h.goods(1.2, 7.5, (1.5, 2.0), ("gold", "green", "lamp"), 9)
h.lights(.8, 8.4, 2.7, -1.0, 5)
h.cafe(1.9, -.8)
h.cafe(6.6, -.8)
# Moor Street has no picture of its own: a white wall, with the black board and ledge that go round the corner.
h.use(2)
h.face(C, DEEP, H, [])
h.parapet(C, H, T)
h.f.box(T, 0, h.W, head, top, 0, .1, (4,))
h.slope(T, 0, h.W, 9.95, 9.6, .45, .22)
h.use(0)
h.save()
