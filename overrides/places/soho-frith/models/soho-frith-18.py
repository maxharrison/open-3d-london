from common_low1 import *

C, T, IN = "stucco", "stucco:trim", "stucco:in"
h = House("18", BASE | {C: (0xe9e6dc, 0, .85), T: (0xaaa391, 0, .65), IN: (0xefe6d6, 0, .8), "brick": (0x8d8478, 0, .9),
                        "wood": (0x8a6a48, 0, .7), "pink": (0xc25578, 0, .7), "pot": (0xa8653f, 0, .8)}, (128, 420, 750, 135, None))
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.j["fronts"][0]["height"]
head = Y(545)
h.shell(C, head, H, inner=IN, floor="wood")
wins = []
for xs, y0, y1, hood in ((((228, 261), (264, 298)), 207, 277, 205), (((158, 198), (249, 290), (337, 379)), 308, 391, 301), (((163, 201), (252, 291), (341, 381)), 448, 515, 0)):
    for a, b in xs:
        w = h.rect(a, b, y0, y1)
        wins.append(w)
        h.win(w, C, 2, 4, sill=T)
        x0, h0, x1, h1 = w.bounds
        if hood:
            f.box(T, x0 - .06, x1 + .06, h1 + .03, h1 + .17, 0, .09)
        else:
            f.relief("sash", w.buffer(.07, join_style="mitre").difference(w).intersection(s.box(0, h0, W, 99)), 0, .03)
f.box(T, X(224), X(302), Y(183), Y(173), 0, .09)
h.face(C, head, H, wins)
h.parapet(C, H, C)
# The brick edge and the downpipe on the left.
f.box("brick", 0, X(150), Y(515), H, -.05, .015)
f.box("iron", X(148), X(154), Y(515), Y(165), .01, .1)
f.box("iron", X(145), X(158), Y(165), Y(155), 0, .14)
# The board.
bh = Y(548)
bt = Y(512)
f.box(T, 0, W, bh, bt, -.25, .08)
f.box("stone", 0, W, bt, bt + .06, -.05, .13)
h.sign("MAJANG DONG", X(250), X(412), bh + .2, bt - .22, .082, "iron", .13)
for x in (X(140), X(162)):
    f.box("iron", x, x + .08, bt - .35, bt - .25, .08, .15)
# The shop front with its traceried lights.
big = s.box(X(149), Y(668), X(292), Y(603))
tr = s.Polygon([(X(149), Y(600)), (X(292), Y(600)), (X(292), Y(592)), (X(255), Y(578)), (X(220), Y(575)), (X(185), Y(578)), (X(149), Y(592))])
side = f.opening((X(298) + X(338)) / 2, (X(338) - X(298)) / 2, Y(668), Y(574), True, 10)
door = h.rect(349, 398, 598, 742)
h.face(T, DEEP, bh, [big, tr, side, door])
h.win(big, T, 6, 3, -.14, None, T, False, "clear")
h.win(tr, T, 1, 1, -.14, None, "sash", False, "clear")
for k in range(4):
    a, b = X(149) + k * (X(292) - X(149)) / 4, X(149) + (k + 1) * (X(292) - X(149)) / 4
    c = (a + b) / 2
    for p, q in (((a, Y(601)), (c, Y(580))), ((c, Y(580)), (b, Y(601))), ((c, Y(601)), (c, Y(580)))):
        line(f, "sash", p, q, .03, -.12)
h.win(side, T, 2, 3, -.14, None, T, False, "clear")
c = (side.bounds[0] + side.bounds[2]) / 2
for dx in (-.3, .3):
    line(f, "sash", (c + dx, Y(603)), (c - dx * .3, Y(580)), .03, -.12)
h.door(door, T, "iron", door.bounds[3] - Y(625), frame=T)
for k in range(3):
    x = door.bounds[0] + .08 + k * (door.bounds[2] - door.bounds[0] - .16) / 2
    line(f, "iron", ((door.bounds[0] + door.bounds[2]) / 2, Y(622)), (x, Y(602)), .025, -.16)
# Pilasters, stall panels, sill and lamp.
for a, b in ((136, 148), (292, 298), (339, 348), (400, 414)):
    f.box(T, X(a), X(b), 0, bh, 0, .06)
    f.box("stone", X(a) - .02, X(b) + .02, bh - .2, bh - .08, 0, .09)
for a, b in ((155, 215), (225, 288)):
    p = s.box(X(a), Y(735), X(b), Y(682))
    f.relief(T, p.difference(p.buffer(-.05, join_style="mitre")), 0, .035)
f.box("stone", X(145), X(342), Y(674), Y(668), -.1, .1)
f.box("sash", X(353), X(366), Y(585), Y(570), 0, .12)
# Inside.
h.goods(.3, 3.0, (1.4, 2.1), ("brick", "sash", "stucco:trim", "pink"), 6)
for c, d in ((.9, -.9), (2.2, -1.2)):
    h.table(c, d)
f.box("pink", X(303), X(333), .7, 2.4, -.6, -.55)
h.chimneys("brick", H)
h.save()
