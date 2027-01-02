from block import *

C, P, K, IN = "stucco", "stucco:pink", "sash:dark", "stucco:in"
h = Block("55", BASE | {C: (0xb5a890, 0, .85), P: (0xd98f98, 0, .8), K: (0x2a2624, .1, .5), IN: (0xc09066, 0, .8),
                        "wood": (0x80512e, 0, .7), "lamp": (0xffc260, 0, .4), "sash:neon": (0xf06aa0, 0, .4),
                        "green": (0x5a8a40, 0, .8)}, [(170, 476, 815, 148)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(600)
h.body(C, head, inner=IN, floor="wood")
cols = [(204, 295), (345, 439)]
top, mid, low = h.wins(cols, 244, 296), h.wins(cols, 374, 441), h.wins(cols, 520, 590)
h.face(C, head, H, top + mid + low)
for row in (top, mid, low):
    for w in row:
        h.win(w, C, 4, 1, -.18, None, K)
        x0, y0, x1, y1 = w.bounds
        f.box(K, x0, x1, y1 - .34, y1 - .28, -.18, -.14, (4,))
        f.box(K, x0, x1, y0 + .26, y0 + .31, -.18, -.14, (4,))
        f.box(K, x0 - .05, x1 + .05, y1, y1 + .09, 0, .05, (4,))
for py, n in ((300, 2), (445, 2)):
    f.box(C, X(198), X(446), Y(py + 5), Y(py - 3), 0, .08, (4,))
for a, b in ((244, 296), (374, 441), (520, 590)):
    p = s.box(X(300), Y(b), X(341), Y(a))
    f.relief(C, p.difference(p.buffer(-.07, join_style="mitre")), 0, .03)
f.box("stone", 0, W, H - .2, H + .07, -.4, .08)
# The pink shop
door = s.box(X(188), .1, X(250), Y(664))
win = s.box(X(299), Y(752), X(437), Y(662))
h.face(P, DEEP, head, [door, win], .03)
f.box(P, 0, W, Y(654), head, .03, .09, (4,))
f.box(P, 0, W, head, head + .1, 0, .15)
f.box("slate", 0, W, head + .1, head + .16, 0, .15)
h.sign("JOE & THE JUICE", X(238), X(383), Y(638), Y(612), .105, K, .21)
for c in (260, 330, 420):
    f.box("iron", X(c), X(c) + .03, head - .06, head, .09, .15)
h.door(door, P, K, .35, -.5, True, K)
for k in (1, 2):
    f.box("stone", X(188) - .03 * k, X(250) + .03 * k, -.08 * k, .1 - .08 * k, .03, .06 + .03 * k)
h.win(win, P, 4, 1, -.18, None, K, False, "clear")
x0, y0, x1, y1 = win.bounds
f.box(K, x0, x1, y1 - .35, y1 - .29, -.18, -.14, (4,))
f.box(K, X(258), X(440), Y(768), Y(762), .03, .15)
f.box(K, x0, x1, Y(780), Y(770), .03, .07, (4,))
f.box(K, 0, W, -.1, .2, .03, .06, (4,))
line(f, "sash:neon", (x0 + 1.0, 1.75), (x0 + 1.25, 1.85), .05, -.3)
line(f, "sash:neon", (x0 + 1.25, 1.85), (x0 + 1.7, 1.72), .05, -.3)
h.counter(2.4, 5.8, "wood", P)
h.goods(2.0, 6.0, (1.5, 2.0), ("wood", "sash", "green"), 10)
h.cafe(3.4, -.8)
h.cafe(5.4, -.8)
h.lights(1.2, 6.0, 2.5, -1.0, 4)
h.save()
