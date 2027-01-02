from block import *

B, C, K, IN = "brick", "stucco", "sash:black", "stucco:in"
h = Block("52", BASE | {B: (0x55524f, 0, .9), C: (0xd2d0ca, 0, .85), "stucco:grey": (0x9a9892, 0, .85), K: (0x1d1a18, .1, .5),
                        IN: (0xcfa468, 0, .8), "wood": (0x7a3c22, 0, .6), "sash:gold": (0xf0b830, 0, .5), "lamp": (0xffd488, 0, .4)},
          [(110, 461, 868, 140)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
P = "stucco:grey"
head = Y(672)
h.body(B, head, inner=IN, floor="wood")
w1 = h.wins([(238, 338), (368, 412)], 563, 642)
w2 = h.wins([(238, 338), (368, 412)], 418, 478)
w3 = h.wins([(238, 338), (368, 412)], 242, 296)
side = h.wins([(192, 203)], 578, 642) + h.wins([(192, 203)], 430, 482)
h.face(B, head, H, w1 + w2 + w3 + side)
for w in w1 + w2 + w3:
    h.win(w, B, 3 if w.bounds[2] - w.bounds[0] > 1.5 else 1, 2, -.18, None)
for w in side:
    h.win(w, B, 1, 2, -.16, None)
# The striped brick at both sides
for a, b in ((122, 190), (412, 461)):
    py = 250
    while py < 630:
        f.box(B, X(a), min(X(b), W), Y(py + 31), Y(py), 0, .07, (4,))
        py += 62
# Dark fins between the balconies
for a in (205, 345):
    f.box(B, X(a), X(a + 20), Y(642), Y(190), 0, .22, (0, 4))


def wave(pts, thick, d):
    up = [(X(x), Y(y)) for x, y in pts]
    f.relief(C, s.Polygon(up + [(x, y - thick) for x, y in up[::-1]]), 0, d)


curve = [(192, 308), (214, 308), (235, 275), (265, 263), (305, 277), (355, 294), (380, 320), (416, 322)]
wave(curve, .22, .6)
wave([(x, y + (178 if x < 330 else 170)) for x, y in curve], .22, .6)
for lo, hi in ((385, 335), (545, 503)):
    f.box(C, X(228), X(338), Y(lo), Y(hi), 0, .45, (4,))
    f.box(P, X(236), X(330), Y(lo - 5), Y(hi + 5), .45, .46, (4,))
h.sign("LANTEX", X(248), X(318), Y(519), Y(506), .475, K, .11)
h.sign("HOUSE", X(248), X(318), Y(535), Y(522), .475, K, .11)
for a, b, lo, hi in ((178, 199, 420, 355), (366, 410, 405, 355), (178, 199, 565, 515), (366, 410, 557, 515)):
    f.box(C, X(a), X(b), Y(lo), Y(hi), 0, .35, (4,))
    f.box(P, X(a) + .08, X(b) - .08, Y(lo - 7), Y(hi + 7), .35, .36, (4,))
    f.box(C, X(a - 15 if a < 200 else a), X(b if a < 200 else b + 5), Y(hi), Y(hi - 13), 0, .5)
# Railings of the first floor balcony
for a, b in ((110, 190), (220, 338), (360, 458)):
    f.railing("iron", X(a), min(X(b), W), Y(642), Y(613), .1, .3)
# The flat roof that stands out, and its two posts
f.box(P, 0, W, Y(192), H, 0, .6)
f.box(C, 0, W, H, H + .12, -.4, .65)
for a in (205, 345):
    f.box(B, X(a), X(a + 14), Y(250), Y(192), 0, .45, (1, 4))
# Ground floor
f.box(P, 0, W, Y(648), head + .02, 0, .15)
win1 = s.box(X(196), .35, X(252), Y(747))
door = s.box(X(259), .05, X(298), Y(747))
win2 = s.box(X(306), .35, X(368), Y(747))
flat = s.box(X(392), .05, X(437), Y(706))
h.face(P, DEEP, head, [win1, door, win2, flat], .02)
f.box(K, X(174), X(380), Y(746), Y(712), .02, .09)
h.sign("KULU KULU", X(180), X(298), Y(742), Y(718), .105, "sash:gold", .19)
for w in (win1, win2):
    h.win(w, P, 1, 1, -.16, None, "wood", False, "clear")
    x0, _, x1, y1 = w.bounds
    m, r = (x0 + x1) / 2, (x1 - x0) / 2
    arc_ = [(m + r * np.cos(t), y1 - .4 + .4 * np.sin(t)) for t in np.linspace(0, np.pi, 9)]
    f.relief("wood", s.box(x0, y1 - .4, x1, y1).difference(s.Polygon(arc_)), -.12, -.12, "none")
    for c in (m,):
        f.lathe("lamp", c, -.5, [(.05, y1 - .65), (.13, y1 - .5), (.05, y1 - .35)], 6)
h.door(door, P, "wood", .3, -.4, True, "wood")
h.door(flat, P, K, .75, -.25, True, K)
h.sign("76", X(402), X(428), Y(795), Y(778), -.22, "sash", .16)
for a in (140,):
    h.sign("76", X(a - 10), X(a + 14), Y(694), Y(680), .025, K, .16)
for a, b in ((174, 192), (368, 386)):
    f.box("wood", X(a), X(b), 0, Y(746), .02, .07, (0, 4))
h.goods(1.4, 5.0, (1.0, 1.5, 2.0), ("sash", "sash:gold", "wood"), 3)
h.counter(1.4, 5.0, "wood", "wood", -1.6)
h.lights(1.4, 5.2, head - .3, -1.0, 2)
h.save()
