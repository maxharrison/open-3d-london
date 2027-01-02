from green_h6 import *

K = "stucco:cream"
MATS = MATS | {K: (0xd9d0bc, 0, .85), "stucco:block": (0xc9b48a, .2, .25)}
h = start("123", MATS, [(0, 437)], 12.8)
f, X, H = h.f, h.X, h.H
h.body(K, 3.0, inner="stucco:in", floor="wood")
W = lambda *a: W_(h, *a)
strip = W(110, 202, 4.6, 11.9)
we = W(112, 210, .05, 2.55)
side = W(312, 392, .05, 3.0)
h.face(K, DEEP, H, [strip, we, side])
# The glass blocks.
f.reveal(K, strip, -.08, 0)
f.relief("stucco:block", strip, -.08, -.08, "none")
x0, y0, x1, y1 = strip.bounds
for k in range(1, 5):
    c = x0 + (x1 - x0) * k / 5
    f.relief("sash", s.box(c - .015, y0, c + .015, y1), -.072, -.072, "none")
for k in range(1, 24):
    c = y0 + (y1 - y0) * k / 24
    f.relief("sash", s.box(x0, c - .015, x1, c + .015), -.068, -.068, "none")
f.box("stone", x0 - .15, x1 + .15, y0 - .16, y0, -.05, .1, (0, 4))
f.box(K, 0, X(298), 3.55, 3.75, 0, .08, (4,))
# The door to the offices, two leaves of brown wood.
h.door(we, K, "wood", 0, -.3, True, "wood")
c = (we.bounds[0] + we.bounds[2]) / 2
f.box("wood", c - .06, c + .06, .05, 2.5, -.28, -.23)
for y in (1.0, 1.15):
    f.box("sash", we.bounds[0] + .1, we.bounds[2] - .1, y, y + .04, -.28, -.25)
h.sign("WEWORK", X(95), X(220), 2.78, 3.12, .03, "iron", .17)
f.box("iron", X(240), X(272), 1.25, 1.65, 0, .025, (4,))
# The white wall and green side door of the store.
f.box(C, X(298), h.W, 3.75, H, .005, .02, (0, 1, 2, 4))
h.face(G, 0, 3.6, [side], .04) if False else f.relief(G, s.box(X(298), 0, h.W, 3.6).difference(side), .04, .04, "none")
h.door(side, G, G, .6, -.15, False, G)
f.cornice(G, X(298), h.W, 3.55, 3.75, .14, ends=False)
h.chimneys(C, H)
h.parapet(K, H, K)
h.save()
