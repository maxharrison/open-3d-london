from block import *

B, S, IN = "brick", "stone", "stucco:in"
D = "sash:black"
h = Block("80", BASE | {B: (0x8a744c, 0, .9), IN: (0xb89470, 0, .8), "wood": (0x5a3c28, 0, .7), D: (0x2c2f32, 0, .6),
                        "gold": (0xe0b848, .2, .4), "green": (0x35502c, 0, .9), "lamp": (0xffc060, 0, .4)}, [(135, 402, 895, 125)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(655)
h.body(B, head, inner=IN, floor="wood")
arches = [f.opening(X(c), (X(c + 22) - X(c - 22)) / 2, Y(282), Y(205), True, 6) for c in (205, 264, 325)]
w2, w1 = h.rect(182, 350, 382, 486), h.rect(182, 350, 553, 655)
h.face(B, head, H, arches + [w2, w1])
for a in arches:
    h.win(a, B, 2, 2, -.25, None)
    x0, y0, x1, y1 = a.bounds
    ring = a.buffer(.18, quad_segs=2).difference(a).intersection(s.box(x0 - .3, y0 + (y1 - y0) * .55, x1 + .3, 99))
    f.relief(S, ring, 0, .08)
for c in (183, 234, 296, 348):
    f.box(S, X(c - 7), X(c + 7), Y(282), Y(232), 0, .09)
for c in (205, 264, 325):
    f.box(S, X(c - 7), X(c + 7), Y(196), Y(165), 0, .14)
h.band(S, 235, .16, .07, 0, X(170))
h.band(S, 235, .16, .07, X(362), W)
f.cornice(S, 0, W, Y(165), Y(128), .25, ends=False)
h.parapet(B, H, S)
f.cornice(S, 0, W, Y(302), Y(280), .25, ends=False)
f.box(S, 0, W, Y(345), Y(302), 0, .04)
f.cornice(S, 0, W, Y(368), Y(345), .14, ends=False)
for w in (w2, w1):
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 5, 1, -.14, S)
    f.box("sash", x0, x1, y1 - .5, y1 - .43, -.13, -.08, (4,))
    for k in (.33, .66):
        c = x0 + (x1 - x0) * k
        f.box("sash", c - .05, c + .05, y0, y1, -.14, -.05, (4,))
f.box("sash", X(180), X(352), Y(548), Y(490), 0, .04)
for a in (188, 244, 300):
    f.box("sash", X(a), X(a + 45), Y(535), Y(503), .04, .06, (4,))
f.box("sash", X(178), X(354), Y(553), Y(543), 0, .11)
# The dark shop front.
door = s.box(X(170), .05, X(219), Y(712))
win = s.box(X(235), .7, X(392), Y(722))
h.face(D, DEEP, head, [door, win])
h.door(door, D, D, .45, -.25, False, D)
h.sign("22", X(182), X(208), Y(738), Y(722), -.22, "sash", .16)
h.shopwin(win, D, 3)
for a, b in ((140, 160), (222, 232), (396, 402)):
    f.box(D, X(a), min(X(b), W), 0, Y(700), 0, .08)
for a, b in ((140, 160), (383, 402)):
    f.box(D, X(a), min(X(b), W), Y(700), Y(628), 0, .14)
f.cornice(D, 0, W, Y(658), Y(643), .15, ends=False)
f.box(D, X(162), X(380), Y(700), Y(660), 0, .06)
h.sign("BRASSERIE", X(218), X(345), Y(695), Y(672), .07, "gold", .18)
f.railing(D, X(232), W - .02, .02, 1.5, .1, .26)
f.box("green", X(236), W - .04, .05, .9, -.02, .08)
h.cafe(X(310), -.9)
h.goods(X(240), X(385), (1.5, 2.0), ("wood", "gold", "sash"), 2)
h.lights(X(240), X(385), head - .3, -1.0, 3)
f.box("lamp", X(368), X(378), Y(760), Y(745), .08, .14)
h.chimneys(B, H)
h.save()
