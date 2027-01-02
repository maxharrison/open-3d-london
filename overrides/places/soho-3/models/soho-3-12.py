from common import *

B, A, D, U = "brick", "brick:dark", "iron:dark", "sash:blue"
h = House("12", BASE | {B: (0x62382e, 0, .9), A: (0x4a2a24, 0, .9), D: (0x241e1e, .2, .5), U: (0x1c2e60, 0, .6),
                        "sash:grey": (0x45444a, 0, .6), "wood": (0x7a5434, 0, .7), "red": (0xa8302a, 0, .6),
                        "lamp": (0xe8f0f8, 0, .4)}, (295, 742, 1050, -29, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(-29), Y(850)
h.shell(B, head, H)
cols = [(404, 473), (570, 636)]
wins = [h.rect(a, b, y0, y1) for y0, y1 in ((632, 762), (420, 518), (222, 292), (6, 66)) for a, b in cols]
door, shop, way = h.rect(335, 397, 906, 1048), h.rect(446, 574, 860, 1022), h.rect(584, 700, 862, 1048)
h.face(B, head, H, wins)
h.face("sash:grey", DEEP, head, [door, shop, way])
for i, w in enumerate(wins):
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 1, 2, -.14, "stone")
    f.box(A, x0 - .12, x1 + .12, y1 + .02, y1 + .22, 0, .07, (4,))
    if i < 6:
        f.gable(A, x0 - .18, x1 + .18, y1 + .22, .32, 0, .08)
for a, b in cols:
    c = (X(a) + X(b)) / 2
    for py in (590, 378):
        f.box(A, X(a) - .15, X(b) + .15, Y(py), Y(py) + .2, 0, .06, (4,))
        f.box(A, c - .16, c + .16, Y(py) + .2, Y(py) + .7, 0, .08, (4,))
        f.gable(A, c - .45, c + .45, Y(py) + .7, .25, 0, .06)
f.cornice(A, 0, W, Y(150), Y(80), .3, ends=False)
h.door(door, "sash:grey", U, 0)
up = h.rect(335, 397, 838, 896)
f.box(A, up.bounds[0], up.bounds[2], up.bounds[1], up.bounds[3], 0, .02)
for a, b in ((308, 330), (400, 430)):
    f.box("sash:grey", X(a), X(b), 0, Y(832), 0, .08, (0, 4))
    f.box(D, X(a) - .04, X(b) + .04, Y(840), Y(825), 0, .13)
f.box(D, X(295), X(422), Y(795), Y(770), 0, .14)
h.win(shop, "sash:grey", 2, 1, -.14, None, D, False, "clear")
h.door(way, "sash:grey", D, .4, -.3, True, D)
f.box(D, X(420), W, Y(848), Y(760), -.1, .1)
h.sign("RUPERT", X(500), X(700), Y(790), Y(766), .1, "sash", .17)
h.sign("SUPERMARKET", X(468), X(726), Y(820), Y(795), .1, "sash", .17)
h.sign("OFF LICENCE - HALAL MEAT", X(448), X(720), Y(838), Y(826), .1, "sash", .14)
f.box("sash", X(431), X(452), Y(814), Y(793), .1, .12)
h.sign("55", X(428), X(444), Y(780), Y(769), .14, "sash", .15)
h.goods(2.4, W - .4, (.6, 1.2, 1.8), ("red", "sash", "wood", U), 7)
for c in (3.5, 5.5):
    f.box("lamp", c - .06, c + .06, 2.5, 2.56, -1.6, -.4)
h.parapet(B, H)
h.chimneys(B, H)
for a, b in (("wood", "red"),):
    h.m.tris[b] += h.m.tris[a]
    h.m.tris[a] = []
for a, b in (("iron", D),):
    h.m.tris[b] += h.m.tris[a]
    h.m.tris[a] = []
for a, b in (("lamp", "sash"),):
    h.m.tris[b] += h.m.tris[a]
    h.m.tris[a] = []
h.save()
