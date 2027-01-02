from q_h2 import *

B, C = "stucco", "stucco:concrete"
# The second view gives the height of the band at the back as 7.1 m.
h = Block("23", BASE | {B: (0x333436, 0, .85), C: (0x8e8d89, 0, .85), "sash:black": (0x17181a, 0, .45), "sash:grey": (0x8a8a84, 0, .6),
                        "wood": (0x80603c, 0, .7), "stucco:cloth": (0xbdb08a, 0, .9), "stucco:in": (0x3a2e24, 0, .9),
                        "lamp": (0xffc060, 0, .4)},
          [(35, 640, 600, 95), (165, 640, 600, 73)], H=9.6)
Bk, G, Cl, IN_ = "sash:black", "sash:grey", "stucco:cloth", "stucco:in"
H = h.H
head_ = 3.6
h.body(B, head_, inner=IN_, floor="stone")

# Berwick Street
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
big = h.rect(150, 495, 193, 352)
sides = [h.rect(40, 112, 203, 348), h.rect(508, 610, 185, 350)]
h.face(B, head_, H, [big, *sides])
f.reveal(Bk, big, -.42, 0)
f.relief(IN_, big, -.42, -.42, "none")
x0, y0, x1, y1 = big.bounds
for k in range(7):
    c = x0 + (k + .5) * (x1 - x0) / 7
    for z in (y1 - .35, y1 - 1.1):
        f.box("lamp", c - .04, c + .04, z - (k % 2) * .15, z + .08 - (k % 2) * .15, -.42, -.36, (4,))
f.box(Cl, x0, X(367), y0, Y(338), -.2, -.12, (0, 3, 4, 5))
f.box("wood", X(367), x1 - .05, y0, Y(322), -.25, -.1, (4,))
for a in (378, 470):
    f.box(Cl, X(a), X(a + 5), y0, Y(325), -.1, -.08, (4,))
for a in (270, 410):
    f.box(G if a < 300 else Bk, X(a - 14), X(a + 14), Y(338), Y(308), -.3, -.22, (0, 4))
    f.bump("stone", X(a), Y(298), .14, -.25, .06, 5)
f.box(Bk, x0, x1, y0, y0 + .06, -.12, .02, (4,))
for w in sides:
    win(h, w, Bk, 1, 1, d=-.12, sill=None, wood=Bk)
    a, b, c, d_ = w.bounds
    m, n = (a + c) / 2, (b + d_) / 2
    for p, q in (((a, b), (c, d_)), ((a, d_), (c, b)), ((m, b), (c, n)), ((c, n), (m, d_)), ((m, d_), (a, n)), ((a, n), (m, b))):
        line(f, "sash", p, q, .045, -.1)
f.box(C, 0, W, Y(178), H, 0, .12, (4,))
f.box(Bk, 0, W, Y(193), Y(178), 0, .14, (4,))
for a in (118, 133):
    f.box(Bk, X(a), X(a + 8), Y(355), Y(190), 0, .08, (4,))
bx = board(h, Bk, 35, 640, 356, 402, .15)
words(h, "DUCK & RICE", (X(230), X(400), bx[2], bx[3]), G, .32, 0, .152)
# The glazed ground floor stands at the back of the overhang, 3.6 m from the edge of the plan. build.py opens the overhang and puts a wall behind this.
DEEP_ = -3.47
panes = [s.box(X(75), .35, X(300), 3.0), s.box(X(385), .35, X(600), 3.0)]
for w in panes:
    a, b, c, d_ = w.bounds
    f.relief("glass", w, DEEP_ - .034, DEEP_ - .034, "none")
    for k in range(5):
        x = a + k * (c - a) / 4
        f.relief(Bk, s.box(x - .03, b, x + .03, d_), DEEP_ - .02, DEEP_ - .02, "none")
    u, v = (c - a) / 6, (d_ - b) / 4
    for i, j, up in ((0, 0, 1), (1, 1, -1), (0, 2, 1), (1, 3, 1), (3, 0, -1), (2, 1, 1), (3, 2, -1), (2, 3, -1), (4, 1, 1), (5, 0, -1), (4, 3, 1), (5, 2, 1)):
        p = (a + i * u + .05, b + (j + (up < 0)) * v)
        q = (a + (i + 1) * u - .05, b + (j + (up > 0)) * v)
        f.relief("sash", s.LineString([p, q]).buffer(.05, cap_style="flat"), DEEP_ - .006, DEEP_ - .006, "none")
f.relief("glass", s.box(X(312), .1, X(373), 2.5), DEEP_ - .034, DEEP_ - .034, "none")
f.relief(G, s.box(X(341), .1, X(345), 2.5), DEEP_ - .02, DEEP_ - .02, "none")

# Hopkins Street: dark back over an open ground floor
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
opening = s.box(X(222), .0, X(630), Y(425))
h.face(B, DEEP, head_, [opening], 0)
h.face(B, head_, 6.5, [], 0)
f.reveal(Bk, opening, -.45, 0)
for a in (250, 350, 420):
    f.box(Bk, X(a), X(a + 25), 0, Y(480) + (a % 3) * .2, -2.3, -1.8, (0,))
for a, b, z in ((283, 300, 0), (298, 335, 0), (284, 305, .3)):
    f.box("stone", X(a), X(b), z, z + .3, -.6, -.3, (0,))
for k in range(12):
    z = Y(385) + k * (Y(265) - Y(385)) / 12
    f.box(Bk, X(187), X(365), z, z + .07, 0, .04, (4,))
f.box(C, 0, W, Y(250), Y(210), 0, .1, (4,))
top = Y(210)
f.box(B, X(320), W, top, Y(110), -1.0, -.6, (0,))
f.box(C, X(318), W, Y(135), Y(105), -1.05, -.55, (0,))
for a in (335, 392, 448, 505, 562):
    for p, q in ((a, a + 5), (a + 42, a + 47)):
        f.box("sash", X(p), X(q), Y(196), Y(165), -.6, -.56, (4,))
    f.box("sash", X(a), X(a + 47), Y(183), Y(177), -.6, -.56, (4,))
f.box(G, X(200), X(300), top, Y(172), -.7, -.2, (0,))
h.save()
