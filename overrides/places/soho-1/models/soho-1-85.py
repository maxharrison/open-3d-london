from mine_h4 import *

C, IN, K, S = "stucco", "stucco:in", "sash:black", "stone"
h = Block("85", BASE | {C: (0x8b6b49, 0, .9), IN: (0xd0c0a0, 0, .8), K: (0x232527, 0, .5), "wood": (0x6a3222, 0, .6), "gold": (0xd8c040, .1, .6),
                        "green": (0x3f6b45, 0, .7), "red": (0xa8302a, 0, .6), "lamp": (0xffd890, 0, .4)},
          [(143, 485, 895, 172)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(676)
h.body(C, head, inner=IN, floor="wood")
rows = [rects(h, [(189, 239), (266, 345), (372, 425)], a, b) for a, b in ((262, 335), (398, 492), (556, 665))]
h.face(C, head, H, sum(rows, []))
for row in rows:
    for i, w in enumerate(row):
        h.win(w, C, 3, 4, -.08, None)
        trim(f, "sash", w, .06)
        x0, y0, x1, y1 = w.bounds
        if i == 1:
            for k in (.24, .76):
                f.box("sash", x0 + (x1 - x0) * k - .05, x0 + (x1 - x0) * k + .05, y0, y1, -.08, -.02, (4,))
    f.box("iron", row[0].bounds[0] - .1, row[2].bounds[2] + .1, row[0].bounds[1] - .17, row[0].bounds[1] - .08, 0, .07, (4,))
f.box(S, X(298), X(310), Y(358), Y(335), 0, .06)
h.parapet(C, H, C)
for a in (195, 272, 350):
    f.box("stone", X(a), X(a + 50), H + .05, H + .5, -.9, -.5, (0,))
door = s.box(X(178), .05, X(261), Y(737))
gw = s.box(X(298), .5, X(336), Y(762))
gd = s.box(X(342), .05, X(390), Y(762))
gw2 = s.box(X(397), .5, X(438), Y(762))
h.face(K, DEEP, head, [door, gw, gd, gw2])
h.face(S, 0, Y(678), [door], .04, 0, X(290))
h.door(door, S, "wood", .6, -.45, False, K)
h.sign("55", X(185), X(255), Y(770) if False else Y(757), Y(740), -.39, "gold")
h.sign("55", X(195), X(242), Y(722), Y(703), .055, K)
f.box(S, 0, W, Y(699), head, 0, .1, (4,))
for a in (143, 262):
    f.box(S, X(a), X(a + 27), 0, Y(699), .04, .1, (4,))
f.box(K, X(290), W, Y(735), Y(699), 0, .07, (4,))
word(h, "GOLOSO", X(325), X(415), Y(729), Y(706), .075)
h.awning(K, X(290), min(X(470), W - .02), Y(735), Y(748), .4, .2)
h.shopwin(gw, K, 1, K)
h.shopwin(gw2, K, 1, K)
h.door(gd, K, K, .3, -.3, True, K, "sash")
for k in range(6):
    f.box("sash", X(301), X(332), Y(790 + k * 14), Y(785 + k * 14), -.155, -.14, (0, 1, 2, 3, 5))
for a, b in ((298, 336), (397, 438)):
    f.box("stone", X(a), X(b), 0, .45, 0, .05, (4,))
f.box("gold", X(146), X(174), .05, .85, .02, .1)
shop(h, (X(300), X(460)), ("wood", "gold", "green", "red"))
h.counter(X(380), X(470), "stone", "wood")
h.cafe(X(320), -.9)
f.box("sash", X(166), X(180), Y(645), Y(630), 0, .08)
h.save()
