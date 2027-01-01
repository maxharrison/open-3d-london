from h6_h6 import *
B, G, D, N = "brick", "stucco:green", "sash:dark", "lamp:neon"
h = start("112", {B: (0x5e4536, 0, .9), G: (0x7c9a28, 0, .8), D: (0x1e2022, 0, .6), "sash:blue": (0x24427e, 0, .6),
                  N: (0x4cf08a, 0, .4), "brick:arch": (0x80503c, 0, .9)}, (165, 478, 690, 168), 11.2)
H = h.H
head = body(h, B, 500)
f, X, Y, W = h.f, h.X, h.Y, h.W
ws = []
for ys, xs in (((188, 238), [(228, 272), (340, 386)]), ((296, 366), [(231, 274), (342, 389)]), ((420, 498), [(233, 275), (342, 386)])):
    ws += windows(h, B, xs, [ys], 3, 4, "stone", "brick:arch" if ys[0] > 200 else None)
for w in ws:
    x0, y0, x1, y1 = w.bounds
    h.f.box("sash", x0 - .08, x0, y0, y1, 0, .02, (4,))
    h.f.box("sash", x1, x1 + .08, y0, y1, 0, .02, (4,))
h.face(B, head, H, ws)
h.parapet(B, H)
win = shop(h, 218, 343, 650, 567, G, 3, "sash:blue")
d1 = door(h, 349, 377, 578, G, G, glazed=True)
d2 = door(h, 397, 462, 560, D, D, light=.3)
h.face(G, DEEP, head, [win, d1, s.box(X(395), DEEP, W, head)])
h.face(D, DEEP, head, [d2, s.box(0, DEEP, X(395), head)])
f.box(G, 0, W, head - .03, head + .1, 0, .12, (4,))
board(h, 229, 340, 521, 553, D, "PHO PHAM", N, .04, (234, 335))
h.sign("STREET FOOD", X(240), X(335), Y(565), Y(555), .02, D, .17) if False else None
board(h, 342, 394, 521, 551, "stone", None)
f.box("sash:blue", X(186), X(209), Y(636), Y(585), 0, .07)
f.box("sash", X(190), X(205), Y(632), Y(590), .07, .08, (4,))
f.box(N, 0, .06, Y(520), Y(470), 0, .14)
f.box("iron", X(405), X(413), Y(598), Y(580), 0, .05)
f.box("sash", X(455), X(466), Y(620), Y(598), 0, .03)
f.box("iron", X(389), X(392), Y(500), Y(420), 0, .03)
cafe(h, 218, 343)
h.counter(1.0, 3.0)
h.save()
