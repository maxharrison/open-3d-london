from util_h6 import *

Y_, R, C, D = "brick", "brick:red", "stucco", "sash:black"
h = start("124", {Y_: (0x9d8a64, 0, .9), R: (0x7c3c2e, 0, .9), C: (0xbab8b2, 0, .85), D: (0x1a1b1e, 0, .6), "stucco:in": (0xcfc6b4, 0, .9)},
          [(0, 1329)], 15.6)
f, H = h.f, h.H
h.body(Y_, 3.5, inner="stucco:in")
L = h.W
bay = L / 6
xs = [(k * bay + .55, (k + 1) * bay - .55) for k in range(6)]
gw = [s.box(a + .15, 1.0, b - .15, 3.15) for a, b in xs]
h.face(C, DEEP, 4.4, gw)
for w in gw:
    h.win(w, C, 3, 2, -.18, "stone", D, True, "clear")
    x0, _, x1, _ = w.bounds
    f.box("sash", x0 + .1, x1 - .1, 1.05, 2.2, -.45, -.42, (0, 1, 2, 3, 5))
h.face(Y_, 4.4, H, [])
for a, b in xs:
    for y0, y1 in ((5.45, 7.25), (9.15, 10.95), (12.8, 14.55)):
        flat(h, s.box(a - .1, y0, b + .1, y1), 5, 1, wood="stone", d=.03)
        f.relief("stone", s.box(a - .1, y1 - .55, b + .1, y1 - .5), .047, .047, "none")
        f.box("stone", a - .28, a - .1, y0, y1, 0, .07, (4,))
for y0, y1 in ((4.4, 5.3), (7.4, 9.0), (11.1, 12.65), (14.7, H)):
    f.box(R, 0, L, y0, y1, 0, .06, (4,))
    f.box("stone", 0, L, y0 - .12, y0, 0, .1, (4,))
    if y1 < H:
        f.box("stone", 0, L, y1, y1 + .12, 0, .1, (4,))
h.parapet(R, H)
h.chimneys(Y_, H)
h.save()
