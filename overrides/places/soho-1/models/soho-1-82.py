import common

_loads = common.json.loads
common.json.loads = lambda t: (lambda j: (j["fronts"].reverse(), j)[1])(_loads(t))
from mine_h4 import *

C, IN, K, R = "stucco", "stucco:in", "sash:black", "red"
h = Block("82", BASE | {C: (0xaebfcc, 0, .85), "stucco:trim": (0xbccbd6, 0, .8), IN: (0xb89068, 0, .8), K: (0x231c1b, 0, .5),
                        R: (0x94383a, 0, .7), "wood": (0x6e4428, 0, .7), "lamp": (0xffc870, 0, .4)},
          [(163, 478, 740, 55)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
T = "stucco:trim"
head = Y(548)
h.body(C, head, inner=IN, floor="wood")
xs = [(199, 251), (284, 338), (372, 427)]
rows = [[seg(h, a, b, y0, y1, r) for a, b in xs] for y0, y1, r in ((135, 208, .16), (262, 362, .16), (430, 533, .1))]
h.face(C, head, H, sum(rows, []))
for k, row in enumerate(rows):
    for w in row:
        h.win(w, C, 3 if k != 1 else 1, 2, -.14, "iron")
        x0, y0, x1, y1 = w.bounds
        hood = s.LineString([(x0 - .08, y1 + .06), ((x0 + x1) / 2, y1 + .22), (x1 + .08, y1 + .06)]).buffer(.045, cap_style="flat")
        f.relief(T, hood, 0, .05)
for w in rows[0]:
    x0, y0, x1, _ = w.bounds
    f.box(T, x0 - .06, x1 + .06, y0 - .5, y0 - .2, 0, .05, (4,))
for a in (172, 258, 346, 444):
    for y0, y1 in ((548, 375), (365, 90)):
        f.box(T, X(a), X(a + 20), Y(y0), Y(y1), 0, .07, (4,))
    f.box(T, X(a - 3), X(a + 23), Y(385), Y(368), 0, .12, (4,))
    f.box(T, X(a - 3), X(a + 23), Y(95), Y(76), 0, .12, (4,))
h.band(T, 376, .1, .09)
f.cornice(T, 0, W, Y(75), H, .22, ends=False)
h.parapet(C, H, T)
win = s.box(X(190), .45, X(390), Y(625))
door = s.box(X(402), .05, X(450), Y(625))
h.face(K, DEEP, head, [win, door])
h.shopwin(win, K, 6, K)
h.door(door, K, K, .35, -.25, True, K)
f.box(K, 0, W, Y(578), head, 0, .08, (4,))
f.box(K, 0, W, head, head + .08, 0, .12, (4,))
h.awning(R, X(181), min(X(495), W - .02), Y(580), Y(620), .8, .14)
for c in (2.2,):
    h.cafe(c, -.9)
h.goods(.5, 4.8, (1.5,), ("wood", "sash", R), 5)
h.lights(.5, 4.8, 2.3, -1.0, 1, "sash")
h.counter(3.4, 5.2, "stone", "wood")
f.beam("iron", (X(178), Y(545)), (X(178), Y(100)), .09, .09, .07)
f.box("iron", X(170), X(188), Y(108), Y(92), 0, .14)
h.save()
