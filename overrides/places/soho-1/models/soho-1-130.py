from more_r3 import *

B, C, R, D = "brick", "stucco", "sash:maroon", "sash:black"
h = K("130", BASE | {B: (0x8c4a38, 0, .9), C: (0xd6cdbc, 0, .85), R: (0x6a2a20, 0, .6), D: (0x1c1c1f, 0, .5), "gold": (0xd69a30, 0, .7), "wood": (0x6e4428, 0, .7),
                     "lamp": (0xffc878, 0, .4)}, [(137, 592, 745, 120)], 12.2)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head, top = Y(590), Y(538)
h.body(B, head, inner="in", floor="wood")
cols = [(193, 237), (275, 322), (392, 440), (481, 529)]
rows = ((442, 528, 463), (303, 375, 319), (170, 223, 183))
wins = []
for p, q, _ in rows:
    wins += [h.arch(X(a), X(b), Y(q), Y(p), None, 5) for a, b in cols]
h.face(B, top, H, wins)
for w in wins:
    h.win(w, C, 1, 2, -.18, None)
for p, q, band in rows:
    y = Y(band)
    for a, b in cols:
        c, half = (X(a) + X(b)) / 2, (X(b) - X(a)) / 2
        h.ring(C, c, half, Y(p) - half, half, .26, .1, 5, 0, "none")
        h.keystone(C, c, Y(p) + .02, Y(p) + .46, .24, .15)
        f.box(C, X(a) - .08, X(b) + .08, Y(q) - .13, Y(q), 0, .12, (4,))
    for a, b in ((163, 193), (237, 275), (322, 348), (370, 392), (440, 481), (529, 568)):
        f.box(C, X(a), X(b), y - .1, y + .1, 0, .1, (3, 4, 5))
for py in (381, 231):
    f.cornice(C, 0, W, Y(py) - .1, Y(py) + .08, .14, ends=False)
for a, b in ((137, 162), (348, 370), (568, 592)):
    h.rough(C, X(a), X(b), top, H, .09, "slate", .5)
    f.box(C, X(a) - (.0 if a == 137 else .05), X(b) + (.0 if b == 592 else .05), H, H + .25, -.3, .14)
# Two gables, each with a cornice, light edges and a point.
for a, b in ((150, 354), (364, 580)):
    x0, x1, c = X(a), X(b), (X(a) + X(b)) / 2
    h.roofgable(B, x0, x1, H, 2.15, -6.8, C, .0, .3, .2)
    f.cornice(C, x0 + .55, x1 - .55, H + .18, H + .5, .3)
    f.relief(C, s.Polygon([(c - .55, H + 1.0), (c + .55, H + 1.0), (c, H + 1.65)]), 0, .05)
    f.lathe(C, c, -.0, [(.13, H + 2.1), (.16, H + 2.3), (.02, H + 2.95)], 4)
f.lathe(C, X(359), -.1, [(.15, H + .25), (.17, H + .45), (.02, H + .9)], 4)
h.stacks(B, H)
# Two shop fronts of one restaurant.
w1, d1, w2, d2 = (h.rect(a, b, 618, c) for a, b, c in ((160, 213, 728), (217, 255, 743), (260, 292, 728), (300, 338, 743)))
d3, w3 = h.rect(371, 414, 618, 743), h.rect(421, 561, 612, 706)
h.face(R, DEEP, top, [w1, d1, w2, d2, d3, w3])
for w, n in ((w1, 1), (w2, 1), (w3, 2)):
    h.shopwin(w, R, n, R)
for d in (d1, d3):
    h.door(d, R, R, 0, -.2, True, R)
h.door(d2, R, D, .45, -.2, frame=D)
for a, b in ((137, 153), (342, 366), (568, 592)):
    f.box(D, X(a), X(b), 0, top, 0, .12, (4,))
    f.gable(D, X(a), X(b), top, .28, -.05, .2)
f.box(D, 0, W, top - .12, top + .03, 0, .14, (4,))
for a, b, u, v in ((153, 342, 168, 322), (366, 568, 376, 558)):
    f.box(R, X(a), X(b), head + .05, top - .12, 0, .09, (4,))
    h.sign("BIRYANI KEBAB CHAI", X(u), X(v), Y(578), Y(560), .09, "sash", .2)
    f.box("gold", X(a), X(b), head - .15, head + .04, 0, .26, (4,))
for a, b in ((155, 215), (258, 294), (418, 565)):
    f.box(R, X(a), X(b), .12, .5, 0, .05, (4,))
h.cafe(1.0, -.9)
h.cafe(7.8, -.9)
h.counter(2.2, 4.0, "wood", R)
h.goods(.6, 8.6, (1.55, 2.05), ("gold", "sash", "wood"), 5)
h.lights(.5, 8.8, 2.6, -1.1, 6)
h.save()
