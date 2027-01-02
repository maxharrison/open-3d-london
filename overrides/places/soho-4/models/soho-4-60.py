from util_h4 import *

C, B, D = "stone", "brick", "brick:dark"
h = Block("60", BASE | {C: (0xb9b09c, 0, .85), B: (0x8a7650, 0, .9), D: (0x3c3a38, 0, .8), "stone:grey": (0x8e8a80, 0, .85),
                        "stone:light": (0xcfc7b2, 0, .85), "wood": (0x4a4038, 0, .7), "in": (0x8a8478, 0, .9), "lamp": (0xffd890, 0, .4),
                        "sash:door": (0x8c99a4, .2, .6)}, [(172, 450, 1105, 270), (188, 580, 1030, 135)])
h.keep = ("lamp", "brick", "stone:light")
head = 3.9
h.body(B, head, inner="in", floor="stone")
# Upper James Street.
h.use(0)
f, X, W = h.f, h.X, h.W
H = h.H
G = "stone:light"
big = s.box(X(204), 4.9, X(366), 10.2)
side = [s.box(X(404), a, X(428), b) for a, b in ((4.9, 10.2), (11.5, 13.1), (14.4, 16.0), (17.0, 18.3))]
mid = [s.box(X(208), 11.5, X(362), 13.1), s.box(X(208), 14.4, X(362), 16.0), s.box(X(208), 17.0, X(362), 18.3)]
win = s.box(X(190), .75, X(382), 3.15)
narrow = s.box(X(405), .8, X(430), 3.15)
h.face(C, DEEP, H, [big, win, narrow] + side + mid)
h.win(big, C, 3, 1, -.3, None, "wood")
x0, y0, x1, y1 = big.bounds
for q in (.36, .68):
    f.box("wood", x0, x1, y0 + (y1 - y0) * q - .06, y0 + (y1 - y0) * q + .06, -.3, -.24)
for k in (1, 2):
    c = x0 + (x1 - x0) * k / 3
    f.box("wood", c - .07, c + .07, y0, y1, -.3, -.2)
    f.box("iron", c - .1, c + .1, y0 + (y1 - y0) * .36, y0 + (y1 - y0) * .36 + .3, -.2, -.14)
for w in side:
    h.win(w, C, 1, 3 if w.bounds[3] > 10 and w.bounds[1] < 6 else 2, -.22, None, "wood")
    sill(h, w, G, .08)
for w in mid:
    h.win(w, C, 4, 1, -.25, None, "wood")
    sill(h, w, G, .12)
    h.lintel(G, w, .22, .14, .12)
ring(h, G, big, .22, .08)
for a in (176, 372, 392, 436):
    f.box(C, X(a), X(a + 14), 4.6, 17.0, 0, .09, (0, 4))
    for z in (16.4,):
        f.box(G, X(a) - .03, X(a + 14) + .03, z, z + .25, 0, .14, (4,))
f.cornice(G, 0, W, 10.45, 10.9, .22, ends=False)
f.cornice(G, 0, W, 13.5, 14.0, .25, ends=False)
f.box(G, X(262), X(306), 13.9, 14.35, .05, .12)
f.cornice(G, 0, W, 16.4, 16.8, .2, ends=False)
# The great projecting roof.
f.box("stone:grey", 0, W, H - 1.0, H - .45, 0, .2)
f.row("stone:grey", 0, W, W / 4, .25, H - 1.5, H - .45, 0, .6)
f.box("stone:grey", -.15, W + .15, H - .45, H - .15, -.2, .9)
f.box(G, -.2, W + .2, H - .15, H + .08, -.2, .98)
# Ground floor.
f.cornice(G, 0, W, 4.3, 4.75, .3, ends=False)
f.box(G, X(197), X(376), 3.35, 4.25, 0, .07)
f.box("sash", X(246), X(320), 3.55, 3.95, .07, .09)
f.box("iron", X(248), X(318), 3.58, 3.92, .09, .1)
h.sign("BAUER MEDIA", X(250), X(316), 3.64, 3.86, .1, "sash", .18)
h.shopwin(win, C, 4, "iron")
h.win(narrow, C, 1, 1, -.2, None, "iron")
sill(h, narrow, G)
f.box("iron", X(190), X(382), .05, .75, -.05, .02, (0,))
for k in range(6):
    a = X(190) + k * (X(382) - X(190)) / 6
    f.box("wood", a + .05, a + .16, .12, .65, .02, .04, (4,))
for a in (174, 384, 436):
    f.box(G, X(a), X(a + 12), 0, 3.3, 0, .09, (0, 4))
h.counter(1.5, 4.0, "stone", "wood")
h.lights(1.0, 5.5, 3.0, -.9, 2)
# Bridle Lane, the plain back in yellow brick.
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
H = 17.1
bands = [(Y(680), Y(555)), (Y(385), Y(265))]
rows = [s.box(X(285), a, W - .05, b) for a, b in bands]
vents = [s.box(X(a), 2.9, X(b), 4.0) for a, b in ((262, 308), (352, 448))]
metal = [s.box(X(352), .05, X(448), 2.6), s.box(X(497), .05, W - .05, 2.55)]
over = s.box(X(497), 2.75, W - .05, 4.0)
h.face(B, DEEP, H, rows + vents + metal + [over])
for w in rows:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 4, 1, -.25, None)
    for k in range(5):
        c = x0 + k * (x1 - x0) / 4
        f.box("sash", c - .08, c + .08, y0, y1, -.25, -.12)
    f.box("sash", x0, x1, y0 + (y1 - y0) * .6, y0 + (y1 - y0) * .6 + .06, -.25, -.18)
    f.box(D, x0 - .35, x1, y1, y1 + .35, 0, .15)
    f.box(D, x0 - .4, x1, y0 - .14, y0, 0, .1)
for w in vents:
    x0, y0, x1, y1 = w.bounds
    f.relief(D, w, -.25, -.25, "none")
    f.reveal(D, w, -.25, 0)
    for k in range(3):
        f.box("iron", x0, x1, y0 + .12 + k * .33, y0 + .24 + k * .33, -.25, -.17, (0, 3, 5))
for w in metal + [over]:
    x0, y0, x1, y1 = w.bounds
    f.relief("sash:door" if w is not over else "wood", w, -.18, -.18, "none")
    f.reveal(D, w, -.18, 0)
    f.box("iron", (x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, y0, y1, -.18, -.15)
for a, b in ((190, 262), (308, 352), (448, 497)):
    f.box(D, X(a), X(b), 0, 4.1, 0, .06, (0,))
    for k in range(2, 8, 3):
        f.box("stone:grey", X(a), X(b), k * .5, k * .5 + .03, .06, .065, (0, 1, 3, 5))
f.box("stone:grey", 0, W, 4.1, 4.45, 0, .08)
f.box("sash", X(404), X(426), Y(715), Y(688), 0, .12)
f.box("stone:grey", 0, W, Y(240), Y(225), 0, .12)
f.box("stone:grey", 0, W, Y(225), H, 0, .04)
h.parapet(B, H, "stone")
h.save()
