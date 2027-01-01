from h6_h6 import *
P, T, D, A = "stucco", "sash:teal", "sash:dark", "stone:grey"
h = start("140", {P: (0xdedcd6, 0, .85), T: (0x17a3a8, 0, .6), D: (0x14202a, 0, .5), A: (0x8a8a86, 0, .8), "brick": (0x8a7f72, 0, .9)}, (122, 336, 715, 236), 12.0)
H = h.H
h.keep = ("sash:teal",)
head = body(h, P, 567)
f, X, Y, W = h.f, h.X, h.Y, h.W
ws = []
for y0, y1, xs in ((300, 347, [(172, 207), (256, 292)]), (396, 461, [(169, 202), (253, 288)]), (505, 566, [(166, 199), (250, 282)])):
    for p, q in xs:
        a, b = X(p), X(q)
        w = s.Polygon([(a, Y(y1)), (b, Y(y1)), (b, Y(y0) - .1), ((a + b) / 2, Y(y0)), (a, Y(y0) - .1)])
        h.win(w, P, 2, 4, -.14, "stone", "sash")
        f.relief(A, s.Polygon([(a - .06, Y(y0) - .08), ((a + b) / 2, Y(y0) + .02), (b + .06, Y(y0) - .08), (b + .06, Y(y0) + .08), ((a + b) / 2, Y(y0) + .18), (a - .06, Y(y0) + .08)]), .02, .02, "none")
        ws.append(w)
h.face(P, head, H, ws)
h.parapet(P, H)
f.box("iron", X(325), X(332), Y(565), Y(240), 0, .1)
f.box("sash", X(292), X(305), Y(548), Y(537), 0, .08)
w1 = shop(h, 141, 257, 708, 609, A, 3, D)
d1 = door(h, 261, 294, 610, A, D, glazed=True, light=.3)
h.face(A, DEEP, head, [w1, d1])
board(h, 139, 306, 570, 606, T, "RUNWAY EAST", D, .03, (181, 303))
f.box(D, X(140), X(297), Y(612), Y(608), -.05, .06)
for p in (170, 195, 220, 240):
    f.box("iron", X(p), X(p) + .02, Y(640), Y(610), -.6, -.58, (0, 1, 4))
    f.bump("brick", X(p), Y(645), .14, -.6, .1, 4)
f.box(A, X(126), X(133), Y(600), Y(570), 0, .1)
cafe(h, 145, 290)
h.counter(X(215), X(285))
h.chimneys(P, H)
h.save()
