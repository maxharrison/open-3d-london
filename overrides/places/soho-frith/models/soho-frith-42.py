from common_low2 import *

C, K, IN = "stucco", "stucco:dark", "stucco:in"
IN = "sash"
h = House("42", BASE | {C: (0xeae9e4, 0, .85), K: (0x2e3236, .1, .6), "wood": (0x9a6c34, 0, .7),
                        "leaf": (0x3d5430, 0, .9), "pink": (0xd0506a, 0, .8), "brick:rose": (0xeab8c0, 0, .9)}, (150, 482, 735, 65, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(68), Y(555)
h.shell(C, head, H, inner=IN, floor="wood")
top = [h.rect(a, b, 154, 212) for a, b in ((206, 261), (356, 410))]
mid = [h.rect(a, b, 281, 367) for a, b in ((203, 254), (353, 405))]
low = [h.rect(a, b, 447, 524) for a, b in ((199, 249), (347, 397))]
h.face(C, head, H, top + mid + low)
for w in top + mid + low:
    h.win(w, C, 2, 2 if w in top else 3)
for w in mid:
    x0, _, x1, y1 = w.bounds
    f.pediment(C, x0 - .18, x1 + .18, y1 + .3, .35, 0, .1)
f.row(C, 0, W, .5, .22, Y(106), Y(95), 0, .08)
f.cornice(C, 0, W, Y(95), Y(68), .15, ends=False)
h.parapet(C, H, C)
h.chimneys(C, H)
door = s.box(X(172), .03, X(248), Y(608))
win = s.box(X(262), .55, X(438), Y(608))
h.face(K, DEEP, head, [door, win])
h.win(win, K, 3, 1, -.18, None, "iron", False, "clear")
h.door(door, K, "iron", .45, -.25, True, "iron")
f.box("wood:board" if False else "stone", X(170), X(440), Y(596), Y(569), 0, .08)
h.sign("OLD COMPTON", X(172), X(262), Y(590), Y(574), .082, "iron", .16)
h.sign("BRASSERIE", X(268), X(325), Y(588), Y(578), .082, "iron", .13)
for a in (150, 462):
    f.box(K, X(a), X(a) + .3, 0, head, 0, .08)
# Blossom over the shop front and down its right side.
rng = np.random.default_rng(3)
up = [(x, 540 + 14 * (i % 2) * -1 + rng.uniform(-12, 8)) for i, x in enumerate(range(155, 483, 22))]
band = s.Polygon([(X(155), Y(568)), *[(X(x), Y(y - 10)) for x, y in up], (X(482), Y(568))])
sides = [s.Polygon([(X(a), Y(560)), (X(a + 22), Y(560)), (X(a + 14), Y(610)), (X(a + 24), Y(650)), (X(a + 8), Y(700)), (X(a - 3), Y(630))]) for a in (156, 455)]
f.relief("leaf", s.union_all([band, *sides]).intersection(s.box(0, 0, W, 99)), .02, .09)
spots = [(x, y + rng.uniform(0, 12)) for x, y in up] + [(x, 560) for x in range(190, 460, 90)]
spots += [(x, y) for x in (165, 466) for y in (600, 660)]
for i, (x, y) in enumerate(spots):
    f.bump(("pink", "brick:rose", "pink")[i % 3], X(x), Y(y), rng.uniform(.16, .24), .09, .05, 4)
for a, b in ((155, 175), (455, 478)):
    f.lathe("stone", X((a + b) / 2), .02, [(.08, 0), (.13, .35), (.09, .5)], 6)
h.goods(1.2, W - 1.0, (1.6, 2.1), ("sash", "pink", "leaf"), 3)
for c in (4.6,):
    h.table(c, -.7)
h.save()
