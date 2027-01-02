from big_r3 import *

C, S = "stone", "stucco"
h = Big("63", BASE | EXTRA | {C: (0xcfc6b8, 0, .85), S: (0xb9b7b4, 0, .85), "iron": (0x24272a, .3, .5), "green": (0x1f6a50, .1, .4),
                            "lime": (0x3fae3c, 0, .5), "metal": (0x4c4742, .3, .6), "stucco:box": (0xd8d0c6, 0, .8)})
h.keep = ("green", "lime")
h.cut(0, 1.05), h.cut(1, .7)
H = 13.9
f = h.use(0, 262, 1535)
X, W = h.X, h.W
bays = [(X(295), X(548)), (X(595), X(877)), (X(930), X(1500))]
top, D = 13.0, -.6
up = [box_(bays[0][0], 6.9, bays[0][1], top), box_(bays[1][0], 3.35, bays[1][1], top), box_(bays[2][0], 4.4, bays[2][1], top)]
mid = box_(bays[0][0], 3.4, bays[0][1], 6.55)
ent = box_(bays[0][0], 0, bays[0][1], 2.85)
low = [(bays[1][0], bays[1][1]), (bays[2][0], X(1245)), (X(1308), bays[2][1])]
h.face(C, DEEP, H, [*up, mid, ent] + [box_(a, 0, b, 3.0) for a, b in low], back=1.1)
for w in (*up, mid, ent):
    f.reveal(C, w, D, 0)
    f.box("iron", w.bounds[0], w.bounds[2], w.bounds[1] - .05, w.bounds[1] + .02, -.1, .05)
# Glass at the back of each opening, and a large glass box that stands forward in it, with one green side.
for w, (a, b), n, side, rows in ((up[0], (360, 475), 1, "r", [.55]), (up[1], (665, 797), 1, "r", [.36, .7]), (up[2], (1083, 1405), 2, "l", [.33, .74])):
    x0, y0, x1, y1 = w.bounds
    h.panes(w, "iron", 1, rows, D, .05)
    a, b = X(a), X(b)
    f.box("green", a, b, y0, y1, D, -.08, (0, 1, 2, 5 if side == "r" else 3))
    f.box("glass", a, b, y0, y1, D, -.08, (0, 1, 2, 3 if side == "r" else 5))
    h.panes((a, y0, b, y1), "iron", n, rows, -.08, .03)
h.panes(mid, "iron", 2, [.8], D, .05)
h.quad("iron", *bays[0], 0, 2.85, D)
h.panes((X(372), .05, X(475), 2.5), "iron", 1, 1, D + .02, .08, "lime")
h.panes((X(487), .05, X(528), 2.5), "iron", 1, 1, D + .02, .08, "lime")
f.box("metal", bays[0][0] - .5, bays[0][1], 2.85, 3.1, -.3, .25)
for i, (a, b) in enumerate(low):
    h.shop(a, b, 0, 3.0, C, "iron", (3, 3, 2)[i], -.45, None, .15, None, goods=6, names=("sash", "green", "red", "wood"), shelves=(1.0, 1.5, 2.0))
h.quad("green", X(800), X(812), 0, 3.0, -.4)
h.quad("green", X(1065), X(1078), 0, 3.0, -.4)
# Flat black bars of the railing.
for a, b in ((0, X(352)), (X(483), W)):
    n = int((b - a) / .36)
    for k in range(n):
        x = a + (k + .5) * (b - a) / n
        h.quad("iron", x - .09, x + .09, -.3, 1.2, .2)
    f.box("iron", a, b, .2, .27, .12, .19, (0, 4))
f.box(C, 0, W, H, H + .06, -1, .05)
# Bridle Lane: boxes of pale metal round each window.
f = h.use(1, 420, 1505, 612, .0219, -.57)
X, Y, W = h.X, h.Y, h.W
T, e, g = 10.25, -.22, -.57
shop = (X(460), X(845))
holes = [(X(902), X(993)), (X(996), X(1222)), (X(1282), X(1480))]
h.face(S, DEEP, T, [box_(a, g, b, Y(483)) for a, b in (shop, *holes)], e, back=.5)
h.shop(*shop, g, Y(483), S, "iron", 6, e - .2, (X(690), X(735)), .12, None, out=e, goods=7, transom=Y(520))
for i, (a, b) in enumerate(holes):
    f.reveal(S, box_(a, g, b, Y(483)), e - .15, e)
    h.quad("metal", a, b, g, Y(483), e - .15)
    for k in range(1, 9):
        h.quad("iron", a, b, g + k * .34, g + k * .34 + .05, e - .14)
h.quad("iron", *holes[1], Y(520), Y(512), e - .13)
second = [(422, 475, 0), (505, 597, 1), (657, 755, 1), (788, 840, 0), (910, 1018, 1), (1055, 1113, 0), (1155, 1215, 0), (1320, 1440, 1), (1468, 1496, 0)]
first = [(428, 513, 1), (543, 593, 0), (687, 738, 0), (773, 875, 1), (912, 970, 0), (1003, 1113, 1), (1155, 1217, 0), (1255, 1370, 1), (1420, 1490, 1)]
for row, (p, q) in ((second, (292, 165)), (first, (445, 320))):
    for a, b, wide in row:
        x0, x1, y0, y1 = X(a), X(b), Y(p), Y(q)
        f.box("stucco:box", x0 - .05, x1 + .05, y0 - .05, y1 + .05, e, .24)
        h.panes((x0 + .02, y0 + .02, x1 - .02, y1 - .02), "iron", 1, 1 if wide else [.5], .245, .04)
f.box("iron", 0, W, T, T + .05, -.65, e + .05)
h.body(C, [(h.band_of(-1, 2), H), (h.band_of(2, 19), 21.2), (h.band_of(19, 23), 17.4), (h.band_of(23, 60), T, S)])
h.save()
