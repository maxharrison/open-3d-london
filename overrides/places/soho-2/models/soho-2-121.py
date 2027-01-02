from util_h6 import *

B, P, D, G = "brick", "stone", "sash:black", "sash:olive"
h = start("121", {B: (0x7b4537, 0, .9), D: (0x1b1a19, 0, .6), G: (0x5b584a, 0, .7), "stucco:in": (0xd08a48, 0, .9),
                  "wood": (0x4a2a18, 0, .7), "green": (0x33512c, 0, .9), "lamp": (0xffb050, 0, .4), "sash:gold": (0xd8b46a, 0, .5)}, [(172, 750)], 10.1)
f, X, H = h.f, h.X, h.H
h.body(B, 3.1, inner="stucco:in", floor="wood")
W = lambda *a: W_(h, *a)
xs = [(218, 260), (325, 368), (476, 521), (555, 599), (637, 681)]
top = [W(a, b, 7.05, 8.35) for a, b in xs]
mid = [W(a + 3, b, 4.25, 6.15) for a, b in xs]
shop = [W(195, 290, .8, 2.7), W(305, 440, .8, 2.7), W(548, 690, .8, 2.7)]
doors = [W(470, 532, .05, 2.75)]
h.face(B, DEEP, H, top + mid + shop + doors)
for w in top + mid:
    h.win(w, B, 1, 2, -.14, P)
    x0, y0, x1, y1 = w.bounds
    c, r = (x0 + x1) / 2, (x1 - x0) / 2
    big = y0 < 6
    R = r + (.25 if big else .12)
    base = y1 + .02
    rise = .6 if big else .35
    arc_ = lambda k, up: [(c + k * np.cos(t), base + up * np.sin(t)) for t in np.linspace(0, np.pi, 6)]
    f.relief(P, s.Polygon(arc_(R + .1, rise + .1) + arc_(R, rise)[::-1]), .025, .025, "none")
h.face(D, 0, 3.45, shop + doors, .03)
for w in shop:
    h.shopwin(w, D, 3, D)
h.door(doors[0], D, "wood", .5, -.18, True, D)
f.box(P, 0, h.W, 6.25, 6.37, 0, .07, (4,))
f.box(P, 0, h.W, 9.5, 9.65, 0, .08, (4,))
f.cornice(B, 0, h.W, 9.8, H, .14, ends=False)
f.box(D, 0, h.W, 3.45, 4.05, 0, .08, (4,))
h.sign("THE HAT TAVERN", X(238), X(385), 3.58, 3.9, .095, "sash:gold", .14)
for a, b in ((175, 393), (398, 700)):
    h.awning(G, X(a), X(b), 3.3, 2.7, .8, .22, "sash", 12)
for k in range(9):
    f.bump("green", X(405 + k * 30), 4.1 + .08 * (k % 3), .28, .04, .1, 4)
f.box("sash", X(262), X(298), 4.4, 4.85, 0, .05, (4,))
for y in (10.6, 11.15):
    f.box("sash", .05, h.W - .05, y, y + .05, -.25, -.2)
for k in range(9):
    x = .1 + k * (h.W - .25) / 8
    f.box("sash", x, x + .05, H, 11.2, -.25, -.2, (0, 1))
h.goods(1.0, 10.5, (1.3,), ("wood", "sash:gold", D), 9)
h.lights(1.0, 10.5, 2.5, -1.0, 5)
for c in (2.0, 4.5, 9.0):
    h.cafe(c, -.9)
h.chimneys(B, H)
h.save()
