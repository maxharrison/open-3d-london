from mine_h1 import *

C, G, B, SH, D = "stucco", "stucco:grey", "brick", "brick:shop", "sash:dark"
h = Block("01", MATS | {C: (0xd8d1c0, 0, .85), G: (0xc9cacb, 0, .85), B: (0x74483a, 0, .9), SH: (0xc9c2b4, 0, .85),
                        D: (0x1b1d22, 0, .6), "sash:navy": (0x26344c, 0, .6), "red": (0xc8262c, 0, .5)},
          [(118, 1262, 935, 30), (180, 640, 835, 80)], 16.6)
f, X, Y, W = view(h)
cream = Y(160)
head = 3.4
split = X(665)
h.parts(head, [(0, split, cream, C, "slate"), (split, W, 16.6, G, "slate")], inner=IN, floor="wood")
f, X, Y, W = view(h)

# Bateman Street: the cream house.
ups = [h.rect(a, b, t, u) for a, b in ((205, 262), (322, 372), (420, 470), (530, 610))
       for t, u in ((245, 340), (415, 508), (578, 690))]
fascia0, fascia1 = 3.45, Y(690)
shop = [s.box(X(170), .6, X(245), 2.9), s.box(X(297), .6, X(466), 2.9), s.box(X(520), .6, X(604), 2.9)]
h.face(C, head, cream, ups, s1=split)
for w in ups:
    h.win(w, C, 2, 1, -.25, None)
    f.box(C, w.bounds[0] - .07, w.bounds[2] + .07, w.bounds[1] - .1, w.bounds[1], -.05, .09, (0, 4))
h.face(B, 1.05, head, shop, s1=split)
h.face("stone", DEEP, 1.05, shop, s1=split)
for w in shop:
    h.shopwin(w, B, 2, D)
f.box("stone", 0, split, cream, cream + .1, -.4, .06, (0, 3, 4, 5))
board(h, "Nando's", .05, split, fascia0, fascia1, D, "red", size=.55, thick=.2)
for a, b in ((130, 290), (295, 470), (505, 615)):
    f.m.hexa(D, [f.at(X(a), 3.31, 0), f.at(X(a), 2.81, .6), f.at(X(b), 2.81, .6), f.at(X(b), 3.31, 0), f.at(X(a), 3.35, 0), f.at(X(a), 2.95, .6), f.at(X(b), 2.95, .6), f.at(X(b), 3.35, 0)], (0, 2))
inside(h, X(300), X(465), 0, True)

# The brick strip and the grey house with wide windows.
wide = [h.rect(a, b, t, u) for a, b in ((737, 908), (1010, 1180)) for t, u in ((190, 278), (375, 468), (562, 662))]
low = [s.box(X(710), .35, X(935), 2.9), s.box(X(975), .35, X(1225), 2.9)]
top = 16.6
h.face(B, head, top, [], s0=split, s1=X(712))
h.face(G, head, top, wide, s0=X(712))
for w in wide:
    h.win(w, G, 2, 1, -.28, None)
for a, b in ((943, 985),):
    f.box(B, X(a), X(b), fascia1, Y(160), 0, .02, (4,))
for a in (712,):
    f.box(G, X(a), X(a + 22), fascia1, top - .8, 0, .09, (0, 4))
for py in (300,):
    f.box(G, X(712), W, Y(py) - .09, Y(py) + .09, 0, .11, (4,))
f.box(G, X(665), W, top - .75, top - .2, 0, .15, (3, 4, 5))
h.face(D, DEEP, head, low, s0=split)
for w in low:
    h.shopwin(w, D, 3, D)
f.box(D, split, W, fascia0, fascia1 + .15, 0, .07, (4,))
f.m.hexa(D, [f.at(X(720), 3.31, 0), f.at(X(720), 2.81, .6), f.at(W, 2.81, .6), f.at(W, 3.31, 0), f.at(X(720), 3.35, 0), f.at(X(720), 2.95, .6), f.at(W, 2.95, .6), f.at(W, 3.35, 0)], (0, 2))
inside(h, X(730), X(950), 0, True)
f.box("iron", X(665) - .06, X(665) + .06, 3.4, cream, 0, .1, (0, 1, 2, 4))

# Frith Street: door to number 10 and two windows of the restaurant.
h.H = 14.0
f, X, Y, W = view(h, 1)
H = cream
ups = [h.rect(a, b, t, u) for a, b in ((224, 300), (358, 434), (494, 572))
       for t, u in ((152, 248), (312, 420), (480, 600))]
fy0, fy1 = 3.45, 4.25
door = s.box(X(228), .03, X(306), 2.45)
shop = [s.box(X(363), .85, X(447), 2.9), s.box(X(501), .85, X(586), 2.9)]
h.face(C, head, H, ups)
for w in ups:
    h.win(w, C, 2, 1, -.25, None)
f.box("stone", 0, W, H, H + .1, -.4, .06)
split = X(308)
h.face("sash:navy", DEEP, fy1, [door], s1=split)
h.face(B, 1.05, head, shop, s0=split)
h.face("stone", DEEP, 1.05, shop, s0=split)
h.door(door, "sash:navy", D, .0, -.35, True, D)
h.sign("10", .4, X(306), 2.85, 3.3, .02)
for w in shop:
    h.shopwin(w, B, 2, D)
board(h, "Nando's", split, W - .02, fy0, fy1, D, "red", size=.5, thick=.2)
for a, b in ((362, 475), (500, 640)):
    a, b = X(a), min(X(b), W)
    f.m.hexa(D, [f.at(a, 3.31, 0), f.at(a, 2.81, .55), f.at(b, 2.81, .55), f.at(b, 3.31, 0), f.at(a, 3.35, 0), f.at(a, 2.95, .55), f.at(b, 2.95, .55), f.at(b, 3.35, 0)], (0, 2))
inside(h, X(360), X(590), 0, True)
# The set-back roof storey.
f.box(C, X(270), X(482), H - .35, 15.3, -2.4, -1.4, (0,))
f.box("slate", X(265), X(488), 15.3, 15.45, -2.5, -1.3, (3, 4, 5))
for a in (360,):
    f.box("glass", X(a), X(a + 45), H + .35, 15.05, -1.4, -1.37, (0, 1, 4))
h.save()
