from block_high2 import *

B, C, IN = "brick", "stone", "stucco:in"
D = "sash:dark"
h = Block("44", BASE | {B: (0x75493c, 0, .9), IN: (0xb8845c, 0, .8), D: (0x1c1d20, 0, .5), "sash:blue": (0x47607e, 0, .7),
                        "wood": (0x6e4428, 0, .7), "gold": (0xc8a868, .3, .4), "red": (0x8c2c28, 0, .6),
                        "stucco:cream": (0xcfc8b4, 0, .8), "lamp": (0xffc060, 0, .4)},
          [(150, 578, 795, 195), (108, 448, 800, 90)])
P = "stucco:cream"
H = h.H
head = h.use(1).Y(645)
h.body(B, head, inner=IN, floor="wood")
for i in (0, 1):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    if i == 0:
        ups = [h.wins([(260, 298), (430, 458), (503, 527)], 296, 336), h.wins([(227, 266), (290, 325), (430, 455), (479, 502), (524, 547)], 397, 462),
               h.wins([(226, 263), (288, 323), (428, 452), (478, 500), (524, 547)], 520, 592)]
        shop = [s.box(X(198), .4, X(362), Y(650)), s.box(X(412), .4, X(536), Y(655))]
        bands = (215, 345, 478)
    else:
        ups = [h.wins([(176, 227), (325, 376)], 179, 244), h.wins([(171, 222), (321, 373)], 321, 402), h.wins([(168, 220), (318, 370)], 473, 564)]
        shop = [s.box(X(142), .15, X(381), Y(645))]
        bands = (125, 274, 436)
    flat = [w for row in ups for w in row]
    h.face(B, DEEP, H, flat + shop)
    for w in flat:
        h.win(w, B, 2, 2, -.16, None)
        f.box("sash", w.bounds[0] - .07, w.bounds[2] + .07, w.bounds[1] - .1, w.bounds[1], -.05, .09, (0, 4))
        h.lintel("sash", w, .24, .05, .08)
        x0, y0, x1, y1 = w.bounds
        f.box(B, x0 - .02, x1 + .02, y0 - .28, y0 - .11, 0, .02, (4,))
    for py in bands:
        h.band("stone", py, .11, .08)
    f.cornice(B, 0, W, H - .22, H - .02, .14, ends=False)
    h.parapet(B, H, D)
    top = Y(580) if i == 0 else Y(588)
    h.face(P, 0, top, shop, .02)
    f.cornice(P, 0, W, top, top + .2, .15, ends=False)
    piers = ((150, 196), (366, 410), (540, 575)) if i == 0 else ((108, 140), (384, 446))
    for a, b in piers:
        x0, x1 = max(X(a), 0), min(X(b), W)
        f.box(P, x0, x1, 0, top, .02, .09, (0, 4))
        f.box(D, x0, x1, 0, .25, .09, .11, (4,))
        for k in range(1, 6):
            f.box("stone", x0, x1, k * .5, k * .5 + .03, .09, .1, (4,))
    if i == 0:
        # The chimney breast that steps up the middle of Frith Street.
        f.box(B, X(352), X(422), Y(372), H, 0, .1)
        f.box(B, X(338), X(418), H, H + 1.3, -.5, .06)
        f.box("stone", X(335), X(421), H + 1.3, H + 1.38, -.55, .1)
        for a in (355, 372, 390, 405):
            f.box(B, X(a), X(a + 7), Y(290), H + 1.1, .1, .12, (4,))
        for a, py in ((345, 390), (352, 440), (400, 495), (362, 495)):
            f.box("stone", X(a), X(a + 20), Y(py + 10), Y(py - 8), .1, .13, (4,))
        pass
        f.box("iron", X(188), X(194), Y(435), Y(395), 0, .12)
        f.box("sash", X(157), X(191), Y(580), Y(559), 0, .03)
        for a, b in ((204, 415), (430, 560)):
            h.awning(D, X(a), min(X(b), W - .02), Y(606), Y(632), .45, .22)
        pass
        f.box("wood", X(376), X(398), Y(690), Y(658), .09, .12)
        for a in (280, 375):
            h.lamp(a, 578)
        for w in shop:
            h.shopwin(w, P, 3, D)
    else:
        h.awning("sash:blue", X(112), X(389), Y(588), Y(630), .45, .04)
        h.sign("CAFFE", X(230), X(282), Y(607), Y(596), .62, D, .17) if False else None
        f.box(D, X(112), X(389), Y(655), Y(630), .33, .45)
        pass
        f.box("sash:blue", X(140), X(364), Y(627), Y(593), .39, .45)
        h.sign("CAFFE", X(225), X(285), Y(606), Y(595), .452, D, .19)
        h.sign("NERO", X(190), X(320), Y(626), Y(608), .452, D, .22)
        f.box("sash", X(376), X(430), Y(548), Y(524), 0, .03)
        for a in (183, 253):
            h.lamp(a, 570)
        f.box("iron", X(110), X(117), .2, Y(120), 0, .11)
        x0, y0, x1, y1 = shop[0].bounds
        h.shopwin(s.box(x0, y0, x1, y1), P, 5, D)
        f.box(D, x0, x1, .15, .75, -.17, -.13)
    for w in shop:
        x0, _, x1, _ = w.bounds
        n = max(1, int((x1 - x0) / 2.6))
        for k in range(n):
            h.cafe(x0 + (k + .5) * (x1 - x0) / n, -.75 - .25 * (k % 2))
h.use(1)
h.counter(1.6, 5.4, "wood", D)
h.goods(1.4, 5.8, (1.5, 2.0), ("sash", "gold", "red", "wood"), 7)
h.lights(1.0, 6.0, 2.4, -.8, 3)
h.use(0)
h.goods(1.5, 5.5, (1.6,), ("sash", "gold", "red", "wood"), 7)
h.lights(1.0, 6.5, 2.4, -.8, 3)
h.save()
