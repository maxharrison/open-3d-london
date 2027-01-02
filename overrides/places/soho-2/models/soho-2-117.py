from util_h6 import *

B, R, G, D = "brick", "brick:red", "stucco:grey", "sash:dark"
h = start("117", {B: (0x77604c, 0, .9), R: (0x935140, 0, .9), G: (0xa6a4a0, 0, .85), D: (0x4d5053, 0, .6), "wood": (0x8a6a48, 0, .7), "stucco:in": (0xd8d4cc, 0, .9),
                  "stucco:frost": (0xc4cac8, .1, .3), "green": (0x3f6b35, 0, .8), "red": (0xa8304a, 0, .6)}, [(116, 478)], 14.0)
f, X, H = h.f, h.X, h.H
h.body(B, 3.2, inner="stucco:in")
W = lambda *a: W_(h, *a)
xs = [(153, 201), (257, 314), (374, 438)]
ups = [W(a, b, y0, y1) for y0, y1 in ((4.2, 7.15), (8.45, 10.55), (12.05, 13.3)) for a, b in xs]
door, win = W(162, 216, .05, 2.75), W(221, 440, .85, 2.75)
h.face(B, DEEP, H, ups + [door, win])
for i, w in enumerate(ups):
    h.win(w, B, 3, 4 if i < 3 else 2, -.12, "stone")
    h.lintel(R, w, .3, .015, .1)
h.face(G, 0, 3.9, [door, win], .03)
h.door(door, G, "iron", .7, -.25, False, "iron")
h.shopwin(win, G, 5, "sash")
f.box("stucco:frost", win.bounds[0] + .05, win.bounds[2] - .05, .9, 1.95, -.19, -.17, (0, 1, 2, 3, 5))
f.box(G, 0, h.W, 3.8, 3.95, 0, .1)
f.box(D, X(140), X(285), 3.1, 3.72, .03, .1, (4,))
h.sign("STRATEGIC", X(155), X(270), 3.45, 3.65, .112, "sash", .13)
h.sign("ANALYTICS", X(153), X(272), 3.18, 3.38, .112, "sash", .13)
for a in (175, 270, 385):
    f.box("iron", X(a), X(a + 45), 4.2, 4.35, 0, .14)
    f.bump("green", X(a + 22), 4.5, .22, .06, .08, 4)
f.railing("iron", .05, h.W - .05, 0, 1.0, .12)
h.goods(1.5, 5.4, (1.0,), ("sash", D), 4)
h.chimneys(B, H)
h.parapet(B, H)
h.save()
