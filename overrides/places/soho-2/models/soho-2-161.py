from mine_h8 import *

D, K = "stucco:dark", "sash:black"
h = Block("161", BASE | WARM | {D: (0x303236, 0, .7), K: (0x141518, 0, .5), "wood": (0x7a5434, 0, .7), "red": (0xa8302a, 0, .6), "sash:blue": (0x2c4c8c, 0, .6)},
          [(118, 405, 620, 285)], 5.7)
H, f, X, Y, W = h.H, h.f, h.X, h.Y, h.W
head = Y(392)
h.body(D, head, floor="wood")
win = R(h, 145, 392, 405, 592)
h.face(K, DEEP, head, [win])
h.shopwin(win, K, 2, K)
x0, y0, x1, y1 = win.bounds
for k in range(1, 12):
    c = x0 + k * (x1 - x0) / 12
    f.box("iron", c - .012, c + .012, y0, y1, -.13, -.11, (0, 1, 4))
for k, n in enumerate(("red", "sash", "sash:blue", "sash", "red")):
    f.box(n, X(155 + k * 32), X(178 + k * 32), y0 + .02, y0 + .55, -.35, -.3, (0,))
h.face(D, head, H, [], .03)
f.box(K, 0, W, head, head + .15, .03, .14)
f.box(D, 0, W, Y(355), Y(345), .03, .1)
c = X(122)
for k, n in enumerate(("sash", "red", "sash", "sash:blue", "sash", "red")):
    f.lathe(n, c, .13, [(.09, Y(445) + k * .15), (.09, Y(445) + (k + 1) * .15)], 6)
f.lathe("iron", c, .13, [(.11, Y(445) + .9), (.02, Y(445) + 1.05)], 6)
h.goods(.4, 3.1, (1.4, 1.9), ("sash", "red", "wood"), 5)
for c in (1.0, 2.5):
    h.cafe(c, -1.3, "iron") if c < 0 else f.box("iron", c - .25, c + .25, .04, .9, -1.6, -1.1, (0,))
h.lights(.4, 3.1, 2.4, -.8, 3)
roof_edge(h, D, H, K)
h.save()
