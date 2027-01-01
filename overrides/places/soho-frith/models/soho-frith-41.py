import shapely as s
from common_high1 import DEEP, House

h = House("41", {"stucco": (0xdedfdf, 0, .8), "stucco:trim": (0xecece8, 0, .75), "stucco:cream": (0xdcd9c8, 0, .6), "sash": (0xf0efe9, 0, .6),
    "slate": (0x62656a, .1, .7), "iron": (0x1c1e20, .3, .5), "stone": (0x8c8a84, 0, .8), "glass": (0x93a9b8, .3, .1), "clear": (0xbfd0d4, .1, .05),
    "room": (0xe8d8b0, 0, .9), "brass": (0x6d9a6a, .1, .6), "brick": (0x9a7350, 0, .9)}, 114, 452, 745, 48)
f, X, Y, W, T, box = h.f, h.X, h.Y, h.W, h.TOP, h.box
TRIM, CREAM = "stucco:trim", "stucco:cream"
HEAD = Y(524)
h.body("stucco", "slate", HEAD)
tops = [h.rect(a, b, 146, 208) for a, b in ((154, 201), (251, 299), (353, 401))]
mids = [h.rect(a, b, 300, 360) for a, b in ((156, 197), (250, 294), (349, 394))]
lows = [h.rect(a, b, 440, 522) for a, b in ((148, 192), (243, 290), (342, 391))]
h.wall("stucco", HEAD, T - .35, [*tops, *mids, *lows])
for w in tops + mids:
    h.sash(w, 2, 1, sill=None, split=False)
for w in lows:
    h.sash(w, 2, 4, sill=TRIM)
for w in tops + mids + lows:
    f.relief(TRIM, w.buffer(.09, join_style="mitre").difference(w), 0, .035, "none")
box(TRIM, 0, W, Y(218), Y(209), 0, .09)
for w in mids:  # Pediments with carving.
    x0, _, x1, h1 = w.bounds
    c = (x0 + x1) / 2
    f.pediment(TRIM, c - .73, c + .73, Y(251), Y(228) - Y(251), 0, .12)
    box(TRIM, x0 - .18, x1 + .18, Y(274), Y(253), 0, .025)
    for k in (-.3, 0, .3):
        f.bump(TRIM, c + k, Y(263) - (.03 if k else 0), .09 if not k else .065, .025, .06)
# The big cornice over the first floor.
f.cornice(TRIM, 0, W, Y(388), Y(362), .14)
f.row(TRIM, 0, W, .4, .14, Y(390), Y(383), 0, .09)
# Pilasters between the first floor windows.
for a, b in ((115, 136), (201, 235), (299, 335), (400, 442)):
    x0, x1 = X(a), X(b)
    box(TRIM, x0, x1, HEAD, Y(412), 0, .05)
    box(TRIM, x0 - .05, x1 + .05, Y(412), Y(404), 0, .11)
    sh = s.box(x0 + .08, HEAD + .25, x1 - .08, Y(425))
    f.relief(TRIM, sh.difference(sh.buffer(-.035, join_style="mitre")), .05, .075)
box(TRIM, 0, W, Y(404), Y(396), 0, .07)
# The main cornice and the attic block.
f.cornice(TRIM, 0, W, Y(100), Y(66), .3)
f.row(TRIM, 0, W, .3, .13, Y(106), Y(98), 0, .1)
box("stucco", 0, X(325), T, T + .8, -1.2, -.25, (0,))
box(TRIM, 0, X(328), T + .8, T + .9, -1.25, -.2)
box("iron", X(420), X(430), Y(498), Y(478), 0, .04)
# The shop front in cream, with no name on the board.
box(CREAM, 0, W, Y(575), HEAD, -.3, .07)
box(CREAM, 0, W, HEAD - .02, HEAD + .06, -.1, .14)
box(CREAM, 0, W, Y(578), Y(573), -.1, .1)
for a in (165, 275, 385):
    h.lamp(X(a), Y(538), "iron", "sash", .13)
for a, b in ((114, 145), (335, 363), (406, 452)):
    x0, x1 = X(a), X(b)
    box(CREAM, x0, x1, DEEP, Y(575), -.35, .03)
    box(CREAM, x0, x1, .0, .3, .03, .06)
    box(CREAM, x0, x1, Y(592), Y(575), .03, .06)
# The lattice door on the left.
a, b = X(145), X(205)
box(CREAM, a, b, DEEP, .12, -.55, -.1)
f.window(s.box(a, .12, b, Y(592)), -.4, 4, 7, .04, .06, "room", "iron")
box(CREAM, a, b, Y(592), Y(575), -.4, -.05)
# The shop window.
a, b = X(205), X(335)
box(CREAM, a, b, DEEP, .22, -.25, -.08)
for p, q in ((205, 225), (225, 265), (265, 297), (297, 335)):
    f.window(s.box(X(p), .22, X(q), Y(578)), -.15, 1, 1, .03, .045, "clear", CREAM)
# The door to the flats with its light.
box(CREAM, X(363), X(406), Y(590), Y(575), -.3, -.05)
h.door(CREAM, X(363), X(406), .15, Y(590), -.18, .6, False, "iron")
for a in (357, 411):
    f.lathe("iron", X(a), .09, [(0, Y(612)), (.05, Y(606)), (.04, Y(596)), (0, Y(593))], 7)
# The room: a striped cart, a figure form, shelves and a rail of clothes.
h.room(X(206), X(334), .22, Y(580))
h.shelves(X(288), X(330), (1.0, 1.45, 1.9), 4, ("stone", "sash", "brass", "brick"), shelf="brick")
c0, c1 = X(268), X(322)
box("sash", c0, c1, .6, 1.1, -1.1, -.6)
for x in (c0 + .08, c1 - .08):
    box("brick", x - .02, x + .02, 1.1, 1.85, -.7, -.66)
    ring = s.Point(x, .5).buffer(.27, quad_segs=2)
    f.relief("iron", ring.difference(ring.buffer(-.045)), -.6, -.55)
n = 6
for k in range(n):
    f.sweep("brass" if k % 2 else "sash", [(-.45, 1.83), (-.45, 1.88), (-1.05, 2.08)][::-1], c0 + (c1 - c0) * k / n, c0 + (c1 - c0) * (k + 1) / n, False)
    box("brass" if k % 2 else "sash", c0 + (c1 - c0) * k / n, c0 + (c1 - c0) * (k + 1) / n, 1.74, 1.84, -.47, -.45)
f.lathe("brick", X(237), -.7, [(.16, .22), (.02, .26), (.02, 1.0)], 8)
f.lathe("sash", X(237), -.7, [(.1, 1.0), (.14, 1.2), (.11, 1.35), (.19, 1.6), (.06, 1.72), (.06, 1.8), (0, 1.82)], 10)
box("iron", X(212), X(258), 1.75, 1.78, -2.1, -2.07)
for k in range(4):
    box(("stone", "sash", "brick")[k % 3], X(214 + 7 * k), X(219 + 7 * k), .9, 1.7, -2.2, -1.95)
for a in (290,):
    f.lathe("sash", X(a), -1.2, [(0, 2.35), (.15, 2.4), (.08, 2.55), (.01, 2.57), (.01, Y(580))], 8)
h.chimneys("brick", "brick")
h.save()
