from big_r3 import *

B, C, D = "brick", "stone", "metal"
h = Big("29", BASE | EXTRA | {B: (0x967f67, 0, .9), C: (0xc4bfb4, 0, .85), D: (0x6b6a6a, .3, .5), "iron": (0x2b2d30, .3, .5), "red": (0x9c3d30, 0, .7),
                            "green": (0x6f8a3c, 0, .7), "tile": (0x2b2f55, 0, .4)})
h.cut(0, .9), h.cut(1, .5, 1.75)
H = 10.3
f = h.use(0, 150, 1315, 630, H / 575)
X, Y, W = h.X, h.Y, h.W
r1, r2 = (Y(416), Y(287)), (Y(247), Y(113))
xs = [(210, 540), (590, 797), (845, 1040), (1085, 1265)]
ops = [box_(X(a), r[0], X(b), r[1]) for a, b in xs for r in (r1, r2)]
low = [(225, 540), (590, 790), (840, 1022), (1075, 1240)]
head = Y(465)
h.face(B, DEEP, H, ops + [box_(X(a), 0, X(b), head) for a, b in low], back=.95)
for w in ops:
    f.reveal(B, w, -.8, 0)
    f.box("iron", w.bounds[0] - .05, w.bounds[2] + .05, w.bounds[1] - .07, w.bounds[1], -.1, .06)
for y0, y1 in (r1, r2):
    t = lambda a, b, c=1: h.panes((X(a), y0, X(b), y1), "iron", c, 1, -.75, .05)
    p = lambda a, b: f.box(D, X(a), X(b), y0, y1, -.8, -.68, (0, 1))
    t(210, 340, 2), p(340, 498), t(498, 540)
    for k in (392, 445):
        h.quad("iron", X(k), X(k) + .03, y0, y1, -.67)
    for a, b, c, e in ((590, 652, 652, 797), (968, 1040, 845, 968)):
        f.box(D, X(a), X(b), y0, y1, -.8, -.1, (0, 1))
        h.quad("iron", X(c), X(e), y0, y1, -.79)
        h.panes((X(c) + .5, y0, X(e) - .5, y1 - .4), "iron", 2, 1, -.77)
        h.quad("glass", X(c), X(e), y0 + .05, y0 + .95, -.12)
        f.box("iron", X(c), X(e), y0 + .95, y0 + 1.02, -.14, -.08)
        f.box("iron", (X(c) + X(e)) / 2 - .02, (X(c) + X(e)) / 2 + .02, y0, y0 + .95, -.12, -.09, (0, 1, 4))
    t(1085, 1112), p(1112, 1202), t(1202, 1265)
for i, (a, b) in enumerate(low):
    x0, x1 = X(a), X(b)
    f.box(D, x0, x1, head - .62, head, -.24, -.06)
    for k in range(3):
        h.quad("iron", x0, x1, head - .5 + .17 * k, head - .46 + .17 * k, -.05)
    h.shop(x0, x1, 0, head - .62, B, "iron", 2, -.2, None, 1.1 if i == 0 else .5, D if i == 0 else "tile", transom=head - .95, deep=1.9 if i < 3 else .65,
           goods=(7, 5, 5, 0)[i], names=("red", "green", "sash", "wood"), shelves=(1.15, 1.6))
f.box("iron", 0, W, H, H + .07, -.9, .04)
h.behind(B, box_(W - 1.9, DEEP, W, 3.8), -.95)          # the back of the pier at the corner
# Berwick Street: dark panels and tall glass over a concrete band. The ground floor stands back under them.
f = h.use(1)
W, b0, b1 = h.W, 3.8, 4.4
parts = [("g", 145, 2), ("p", 145, 0), ("g", 150, 2), ("p", 145, 0), ("g", 215, 3), ("p", 72, 0), ("g", 140, 2), ("p", 70, 0), ("l", 210, 0), ("p", 60, 0)]
k = W / sum(p[1] for p in parts)
h.face(D, b1, H, back=.55)
f.box(C, 0, W, b0, b1, -.2, .14)
f.m.add(C, [[f.at(0, b0, .0), f.at(0, b0, -1.8), f.at(W, b0, -1.8)], [f.at(0, b0, 0), f.at(W, b0, -1.8), f.at(W, b0, 0)]])
t = h.m.tris[C][-1]
if np.cross(t[0][1] - t[0][0], t[0][2] - t[0][0])[1] > 0:
    h.m.tris[C][-1] = t[:, ::-1]
x = 0
for kind, w, n in parts:
    x1 = x + w * k
    if kind != "p":
        for y0, y1 in ((b1 + .05, 7.15), (7.55, H - .15)):
            if kind == "g":
                h.panes((x + .03, y0, x1 - .03, y1), "iron", n, 1, .02, .04)
            else:
                h.quad("iron", x, x1, y0, y1, .02)
                h.panes((x + .4, y0, x1 - .4, y1 - .45), "iron", 2, 1, .03)
                h.quad("glass", x, x1, y0, y0 + 1.0, .1)
                f.box("iron", x, x1, y0 + 1.0, y0 + 1.06, .06, .12)
    h.quad("iron", x - .02, x + .02, b1, H, .07)
    x = x1
for y in (7.15, 7.55):
    h.quad("iron", 0, W, y - .02, y + .02, .06)
f.box("iron", 0, W, H, H + .07, -.5, .06)
G = -1.3
Z = lambda p: (p - 145) * W / 985
Y = lambda p: (634 - p) / 50 * 1.08
shop = (Z(200), Z(725))
doors = [(Z(765), Z(815)), (Z(882), Z(932))]
win = (Z(972), Z(1080))
hs = [box_(a, .03, b, 3.55) for a, b in (shop, *doors, win)]
h.face(B, DEEP, b0, hs, G, back=.5)
h.shop(*shop, .03, 2.75, B, "iron", 5, G - .15, (Z(275), Z(360)), .5, "tile", out=G, goods=9, names=("red", "green", "sash", "wood"))
f.box("iron", *shop, 2.75, 3.55, G - .2, G + .03)
for a, b in doors:
    f.reveal(B, box_(a, .03, b, 3.55), G - .15, G)
    h.quad("wood", a, b, .03, 2.8, G - .15)
    h.panes((a, 2.8, b, 3.55), "iron", 1, 1, G - .15)
    f.box("iron", b - .15, b - .1, 1, 1.2, G - .15, G - .08)
h.shop(*win, .03, 3.55, B, "iron", 1, G - .15, None, .7, "iron", transom=2.8, out=G, goods=3)
top = h.band_of(2, 17).difference(h.band_of(-1, 2, h.fronts[1]))
h.body(B, [(h.plan, H), (top, 13.4, D, H)])
h.save()
