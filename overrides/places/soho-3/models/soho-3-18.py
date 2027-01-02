from q_h2 import *

B, C = "brick", "stone"
h = Block("18", BASE | {"wood": (0x6a4428, 0, .7), B: (0x6f5844, 0, .9), C: (0xcfcabd, 0, .85), "brick:tan": (0xa48c64, 0, .9), "brick:dark": (0x35291f, 0, .9),
                        "sash:dark": (0x2a2d2f, 0, .5), "sash:grey": (0x6f756e, 0, .6), "sash:shade": (0x59605c, 0, .7),
                        "stucco:in": (0xb09878, 0, .9)},
          [(335, 1395, 999, 240), (140, 640, 1000, 130)])
T, K, D, G, Gs, IN_ = "brick:tan", "brick:dark", "sash:dark", "sash:grey", "sash:shade", "stucco:in"
H = h.H
head_ = 4.3
h.body(B, head_, inner=IN_, floor="stone")

# Bridle Lane
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
cols = [(545, 668), (730, 870), (1207, 1340)]
rows = [(322, 388), (465, 560), (632, 743)]
ws = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in cols]
strip = [h.rect(950, 1028, y0, y1) for y0, y1 in ((345, 460), (505, 620), (650, 780))]
h.face(B, head_, H, ws + strip)
for w in ws:
    win(h, w, B, 3, 2, wood="sash", sill=K)
    x0, _, x1, y1 = w.bounds
    f.box(D, x0 - .12, x1 + .12, y1, y1 + .3, 0, .06, (4,))
for w in strip:
    win(h, w, B, 2, 2, d=-.25, sill=C)
    x0, y0, x1, _ = w.bounds
    f.box(D, x0, x1, y0 + .95, y0 + 1.02, 0, .08, (4,))
    f.railing(D, x0, x1, y0, y0 + .95, .05, .3)
# ground floor
low = [h.rect(a, b, 805, 918) for a, b in cols]
doorway = s.box(X(935), .02, X(1045), Y(800))
h.face(B, DEEP, head_, low + [doorway])
for w in low:
    win(h, w, B, 3, 1, wood=D, sill=K, glass="clear")
    x0, y0, x1, y1 = w.bounds
    f.box(D, x0 - .12, x1 + .12, y1, y1 + .22, 0, .06, (4,))
    f.railing(D, x0, x1, y0, y0 + .8, .04, .32)
    h.cafe((x0 + x1) / 2, -1.2)
shop(h, doorway, D, D, 3, True, glass="glass")
f.box(K, 0, X(935), -.3, .75, 0, .04, (4,))
f.box(K, X(1045), W, -.3, .75, 0, .04, (4,))
f.box(C, X(345), X(390), Y(790), Y(765), 0, .04)
f.lathe(D, X(897), .14, [(.08, Y(695)), (.2, Y(640)), (.04, Y(632))], 6)
f.box(D, X(895), X(901), Y(735), Y(695), 0, .14)
pipe(h, 350, H - .2)
f.box(K, 0, W, H - .25, H, 0, .05, (4,))
h.parapet(B, H, D)

# Beak Street
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
bays = [(192, 292), (335, 448), (498, 617)]
ws = [h.rect(a, b, y0, y1) for y0, y1 in ((478, 578), (638, 738)) for a, b in bays]
h.face(B, head_, H, ws)
for w in ws:
    win(h, w, B, 3, 2, sill=C)
for a, b in bays:
    f.box(C, X(a) - .05, X(b) + .05, Y(630), Y(582), 0, .07, (4,))
for a, b in ((140, 188), (292, 335), (449, 497), (620, 640)):
    f.box(T, X(a), min(X(b), W), head_ + .2, Y(450), 0, .08, (0, 4))
    f.box(C, X(a) - .03, min(X(b) + .03, W), Y(450), Y(425), 0, .11, (4,))
f.box(C, 0, W, Y(425), Y(395), 0, .06, (4,))
f.cornice(C, 0, W, Y(370), Y(315), .15, ends=False)
f.box(C, 0, W, Y(315), Y(250), 0, .03, (4,))
f.cornice(C, 0, W, Y(240), Y(190), .15, ends=False)
f.box(C, 0, W, Y(190), H, 0, .02, (4,))
h.parapet(B, H)
# grey ground floor
sides = [(187, 298), (503, 637)]
doors = [h.f.opening((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, .02, Y(800), True, 6) for a, b in sides]
mid = s.box(X(331), .85, X(460), Y(787))
h.face(G, DEEP, head_, doors + [mid], .02)
for w in doors:
    x0, y0, x1, y1 = w.bounds
    f.reveal(G, w, -.22, 0)
    f.relief(Gs, w, -.22, -.22, "none")
    f.box(D, (x0 + x1) / 2 - .09, (x0 + x1) / 2 + .09, y0, y1 - .7, -.22, -.18, (0, 4))
    f.box(D, x0, x1, y1 - .75, y1 - .66, -.22, -.16, (3, 4, 5))
    for k in range(1, 8):
        c = x0 + k * (x1 - x0) / 8
        f.box(G, c - .015, c + .015, .1, y1 - .8, -.22, -.2, (0, 1, 3, 4, 5))
    # dark glass canopy
    top = y1 + .25
    f.m.hexa(D, [f.at(x0, top - .06, .02), f.at(x0, top - .7, .75), f.at(x1, top - .7, .75), f.at(x1, top - .06, .02),
                 f.at(x0, top, .02), f.at(x0, top - .64, .75), f.at(x1, top - .64, .75), f.at(x1, top, .02)])
shop(h, mid, G, G, 4, True)
for k in range(3):
    a = X(334) + k * (X(458) - X(334)) / 3
    for j in range(4):
        f.box(D, a + .08, a + (X(458) - X(334)) / 3 - .08, .18 + j * .14, .24 + j * .14, .02, .035, (0, 1, 3, 4, 5))
for a, b in ((140, 185), (298, 328), (462, 501), (638, 642)):
    f.box(G, X(a), min(X(b), W), 0, Y(775), .02, .12, (0, 4))
    f.box(G, X(a) - .05, min(X(b) + .05, W), Y(775), Y(762), .02, .14, (4,))
f.box(G, 0, W, Y(752), Y(735), 0, .14, (4,))
h.counter(X(340), X(450), d=-1.8)
h.save()
