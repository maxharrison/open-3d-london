from h6_h6 import *
B, M, D, R = "brick", "stucco:maroon", "sash:dark", "brick:arch"
h = start("137", {B: (0x7e432f, 0, .9), R: (0x9a543a, 0, .9), M: (0x4e1a1e, 0, .6), D: (0x1e1a1a, 0, .5), "sash:red": (0x8c3a40, 0, .6),
                  "sash:gold": (0xd0a040, .2, .5)}, (108, 378, 735, 122), 12.3)
H = h.H
head = body(h, B, 548, cap=0)
f, X, Y, W = h.f, h.X, h.Y, h.W
ws = []
for y0, y1, xs in ((160, 231, [(139, 177), (214, 252), (291, 331)]), (309, 394, [(142, 181), (219, 257), (294, 336)]), (449, 548, [(148, 186), (221, 261), (297, 336)])):
    for p, q in xs:
        w = f.opening((X(p) + X(q)) / 2, (X(q) - X(p)) / 2, Y(y1), Y(y0), False) if False else h.rect(p, q, y0, y1)
        h.win(w, B, 1, 2, sill="stone")
        x0, a, x1, b = w.bounds
        f.relief(R, s.Polygon([(x0 - .08, b), (x1 + .08, b), (x1 - .05, b + .2), ((x0 + x1) / 2, b + .27), (x0 + .05, b + .2)]), .02, .02, "none")
        ws.append(w)
h.face(B, head, H, ws)
for p in (134, 209, 286):
    f.box("sash:red", X(p), X(p + 47), Y(250), Y(237), 0, .13)
for p0, q0, p1, q1 in ((108, 278, 165, 420), (286, 255, 318, 410)):
    f.beam("sash", (X(p0), Y(q0)), (X(p1), Y(q1)), .05, .05, .13)
h.parapet(B, H)
f.box("iron", X(368), X(378), Y(550), H + .6, 0, .12)
dl = door(h, 119, 138, 638, "stucco:maroon", D, light=.3)
d2 = door(h, 143, 172, 636, M, D, light=.3)
w1 = shop(h, 198, 366, 712, 636, M, 4, M)
h.face(M, DEEP, head, [dl, d2, w1])
board(h, 106, 378, 550, 602, M, "SAFFRON", "sash", .06, (196, 286))
h.sign("INDIAN CUISINE", X(176), X(310), Y(598), Y(588), .095, "sash", .17)
h.awning(M, X(108), min(X(372), W - .02), Y(604), Y(610), .4, .14)
board(h, 111, 372, 611, 627, M, "TANDOORI - CURRY", "sash", 0, (130, 350), .42)
f.box("sash", X(157), X(183), Y(694), Y(668), .02, .06)
f.box(D, X(250), X(362), Y(700), Y(672), -.14, -.12)
h.sign("SAFFRON SOHO", X(256), X(356), Y(694), Y(680), -.12, "sash", .15)
f.box(M, X(82), X(118), Y(548), Y(505), .01, .14)
cafe(h, 198, 366)
h.chimneys(B, H)
h.save()
