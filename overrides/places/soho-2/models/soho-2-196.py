from h9_h9 import *
C, L, K = "stone", "stone:light", "sash:black"
h, head = start("196", {C: (0xbab3a2, 0, .85), L: (0xcac4b4, 0, .85), K: (0x1c201e, .1, .5), "sash:steel": (0xd5d6d0, .1, .5),
                        "green": (0x5c7a74, .1, .3)}, (135, 1285, 1120, 150), C, 915)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
bays = [(374, 578), (672, 874), (972, 1178)]
rows = [(275, 390), (448, 566), (622, 733), (788, 872)]
wide = [R(h, a, b, y0, y1) for a, b in bays for y0, y1 in rows]
narrow = [R(h, 196, 254, y0, y1) for y0, y1 in ((292, 405), (462, 572), (632, 736), (794, 885))]
flatdoor = R(h, 185, 268, 950, 1115)
shops = [R(h, a, b, 955, 1116) for a, b in ((357, 590), (645, 880), (936, 1170))]
h.face(C, Y(900), H, wide + narrow)
for w in wide:
    h.win(w, C, 5, 3, -.22, None, "sash:steel", False)
for w in narrow:
    h.win(w, C, 2, 3, -.18, None, "sash:steel", False)
for spans, ys in (((bays), (398, 574, 738)), ([(192, 256)], (412, 580, 746))):
    for a, b in spans:
        for py in ys:
            for k in (0, 2):
                f.box(L, X(a + (40 if b - a > 100 else 0)), X(b - (40 if b - a > 100 else 0)), Y(py + 13 * k + 7), Y(py + 13 * k), 0, .08 - .015 * (k == 1), (4,))
for a, b in ((300, 372), (580, 670), (876, 970), (1180, 1240)):
    f.box(L, X(a), X(b), Y(875), Y(190), 0, .12, (4,))
f.box(L, X(140), X(196), Y(875), H + .6, 0, .08, (4,))
f.box(L, X(255), X(298), Y(875), H + .6, 0, .08, (4,))
f.box(C, X(140), X(298), H - .3, H + .9, -.5, 0, (0,))
f.box(L, X(135), X(300), H + .9, H + 1.0, -.55, .1)
f.bump(L, X(220), Y(225), .45, .08, .08, 6)
for a in (475, 782, 1090):
    f.bump(L, X(a), Y(218), .36, 0, .07, 8)
h.band(L, 188, .16, .12, X(300), W)
h.band(L, 165, .14, .15, X(300), W)
h.parapet(C, H)
# Balcony with its rail.
f.box(C, X(322), X(1240), Y(893), Y(872), 0, .15)
f.box("iron", X(325), X(1236), Y(845), Y(845) + .05, .1, .14)
f.box("iron", X(325), X(1236), Y(858), Y(858) + .03, .11, .13, (4,))
for k in range(20):
    a = X(327) + k * (X(1234) - X(327)) / 19
    f.box("iron", a - .02, a + .02, Y(872), Y(845), .11, .13, (0, 1, 4))
h.face(C, DEEP, Y(900), [flatdoor] + shops)
h.door(flatdoor, C, K, .6, -.3, frame=K)
for a, b in ((158, 185), (268, 295)):
    f.box(L, X(a), X(b), 0, Y(915), 0, .08, (0, 4))
f.box(L, X(158), X(295), Y(915), Y(893), 0, .14, (4,))
for i, w in enumerate(shops):
    x0, h0, x1, h1 = w.bounds
    t = h1 - .8
    f.reveal(C, w, -.2)
    f.relief(K, s.box(x0, t, x1, h1), -.2, -.2, "none")
    for k in range(6):
        a = x0 + .12 + k * (x1 - x0 - .15) / 6
        f.box("glass", a, a + (x1 - x0) / 9, t + .14, h1 - .14, -.2, -.185, (0, 1, 3, 4, 5))
    low = s.box(x0, h0, x1, t)
    door = s.box(x0 + (x1 - x0) * .38, h0, x0 + (x1 - x0) * .62, t - .15)
    panes = [s.box(x0 + .15, h0 + .65, x0 + (x1 - x0) * .36, t - .15), s.box(x0 + (x1 - x0) * .64, h0 + .65, x1 - .15, t - .15), door.buffer(-.08, join_style="mitre")]
    f.relief(K, low.difference(s.union_all(panes)), -.2, -.2, "none")
    for p in panes:
        f.relief("clear", p, -.2, -.2, "none")
    for p in panes[:2]:
        a, b, c, d = p.bounds
        f.box("green", a, c, d - .7, d, -.24, -.22, (0, 1, 3, 4, 5))
h.sign("SCREEN HOUSE", X(643), X(893), Y(940), Y(912), .02, K, .13)
h.sign("119", X(208), X(242), Y(932), Y(916), .02, K, .14)
for a in (470, 760, 1055):
    h.counter(X(a - 60), X(a + 60), d=-2.2)
h.lights(X(360), X(1170), head - .2, n=9)
h.chimneys(C, H)
h.save()
