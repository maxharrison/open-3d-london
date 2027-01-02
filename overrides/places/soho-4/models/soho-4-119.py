from block import *

U, P, G = "stucco:grey", "stucco:pale", "sash:green"
h = Block("119", BASE | {U: (0x9aa6ac, 0, .85), P: (0xc2cacc, 0, .8), G: (0x17302c, 0, .5), "sash": (0xe4e6e2, 0, .6),
                         "green": (0x36532a, 0, .9), "lamp": (0xffc874, 0, .4), "wood": (0x8a4a32, 0, .7),
                         "sash:cream": (0xd9c9a0, 0, .7), "in": (0x8f8575, 0, .9)}, [(228, 508, 700, 50)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
h.keep = ("in",)
head = Y(520)
h.body(U, head, floor="wood")
top3 = h.wins([(288, 315), (338, 392), (418, 448)], 225, 310)
first = h.wins([(290, 318), (338, 393), (418, 447)], 385, 462)
first = [first[0], first[1], first[2]]
h.face(U, head, H, top3 + first)
for row in (top3, first):
    for i, w in enumerate(row):
        x0, y0, x1, y1 = w.bounds
        h.win(w, U, 4 if i == 1 else 2, 3, -.2, None)
        f.box(P, x0 - .02, x1 + .02, y1, y1 + .28, -.04, .03, (4,))
        f.box("sash", x0, x1, y0 + (y1 - y0) * .62, y0 + (y1 - y0) * .68, -.19, -.14)
        if i == 1:
            f.box("sash", (x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05, y0, y1, -.19, -.13, (0, 1, 4))
# The blind arch over the middle window and the raised frame of the top floor.
c, half = X(366), (X(400) - X(332)) / 2
outer = f.opening(c, half, Y(380), Y(342), True, 14).difference(f.opening(c, half - .13, Y(380) - .1, Y(342) - .13, True, 14))
f.relief(P, outer, 0, .07)
f.box(P, c - .08, c + .08, Y(342) - .15, Y(342) + .08, 0, .11, (4,))
frame = s.box(X(272), Y(318), X(465), Y(192))
f.relief(P, frame.difference(frame.buffer(-.1, join_style="mitre")), 0, .05)
f.cornice(P, X(280), X(458), Y(328), Y(316), .14)
f.cornice(P, 0, W, Y(150), Y(105), .16, ends=False)
for k in range(15):
    a = X(236) + k * (X(500) - X(236)) / 15
    f.box(P, a, a + .16, Y(168), Y(150), 0, .09, (4,))
h.band(P, 180, .12, .05)
for a in (310, 418):
    f.box(P, X(a), X(a + 24), Y(90), Y(55), 0, .08, (4,))
h.parapet(U, H, P)
for a in (232, 496):
    f.box(P, X(a), X(a + 10), Y(470), Y(190), 0, .04, (4,))
f.box(G, X(231), X(240), Y(470), H, .04, .13, (4,))
# The dark green shop.
top = Y(478)
door = s.box(X(259), 0, X(298), Y(575))
win = s.box(X(304), Y(665), X(411), Y(575))
upper = [s.box(X(259), Y(570), X(298), Y(550)), s.box(X(304), Y(570), X(411), Y(550))]
flat = s.box(X(440), .05, X(484), Y(572))
fan = s.box(X(440), Y(570), X(484), Y(550))
h.face(G, DEEP, top, [door, win, flat, fan] + upper, .02)
h.door(door, G, G, glazed=True, frame=G)
h.door(flat, G, G, frame=G, knob="sash:cream")
for w, n in zip([win, fan] + upper, (2, 1, 1, 3)):
    h.shopwin(w, G, n, G)
f.box(G, X(300), X(415), Y(684), Y(668), .02, .08, (4,))
for a in (231, 416, 492):
    f.box(G, X(a), min(X(a + 16), W), 0, Y(532), .02, .08, (0, 4))
for k in range(12):
    a = X(249) + k * (X(415) - X(249)) / 12
    f.box("sash:cream" if k % 2 == 0 else G, a, a + (X(415) - X(249)) / 12, Y(549), Y(533), .02, .09, (4,))
f.box(G, 0, W, Y(530), top, .02, .12)
h.sign("JIMMY FAIRLY", X(268), X(385), Y(515), Y(489), .13, "sash", .16)
f.cornice(G, 0, W, top, top + .12, .15, ends=False)
f.box("stone", X(499), min(X(506), W), 1.0, 1.5, .03, .07)
for k in range(13):
    a = .2 + k * (W - .4) / 12
    f.bump("green", a, Y(448) + .18 * ((k * 5) % 3 - 1), .34 + .08 * (k % 3), 0, .14, 6)
    if k % 2 == 0:
        f.bump("green", a + .1, Y(420), .22, -.02, .12, 5)
f.box("wood", 3.0, 3.25, Y(665), Y(665) + .3, -.55, -.35)
f.box("wood", 1.7, 3.5, .04, Y(665), -.75, -.3, (0,))
h.goods(.8, 4.0, (1.3, 1.8), ("sash", "lamp", "sash:cream"), 10, -2.35, .12)
h.lights(1.0, 4.4, 2.4, -.8, 3)
h.chimneys(U, H)
h.save()
