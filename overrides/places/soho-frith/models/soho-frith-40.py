from common_low1 import *

C, K, IN = "stucco", "stucco:black", "stucco:in"
h = House("40", BASE | {"stone": (0xc4c1b6, 0, .8), C: (0xebebe6, 0, .85), K: (0x25282a, 0, .5), IN: (0xd9c9a4, 0, .8), "green": (0x2e4f34, 0, .7),
                        "wood": (0x4e2e1e, 0, .6), "gold": (0xb8903c, .3, .5)}, (127, 500, 750, 55, None))
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.j["fronts"][0]["height"]
head = Y(515)
h.shell(C, head, H, inner=IN, floor="wood")
wins = []
for xs, y0, y1, rows in ((((208, 251), (300, 346), (398, 446)), 143, 204, 2), (((204, 246), (295, 341), (393, 440)), 285, 356, 1), (((199, 243), (292, 338), (388, 435)), 440, 514, 1)):
    for a, b in xs:
        w = h.rect(a, b, y0, y1)
        wins.append(w)
        h.win(w, C, 2, rows, sill=None, split=False)
h.face(C, head, H, wins)
# Top floor: hood strips and a sill band.
for c in (229, 323, 422):
    f.box("stone", X(c - 30), X(c + 30), Y(138), Y(131), 0, .07)
f.sweep("stone", [(0, Y(214)), (.08, Y(211)), (.1, Y(206)), (0, Y(205))], 0, W)
# Second floor: pediments.
for c in (221, 319, 420):
    f.pediment("stone", X(c - 41), X(c + 41), Y(249), Y(227) - Y(249), 0, .13)
    f.box(C, X(c - 33), X(c + 33), Y(268), Y(252), 0, .04)
    f.bump(C, c and X(c), Y(260), .13, .04, .08, 3)
# The main cornice and the top cornice.
f.cornice("stone", 0, W, Y(382), Y(357), .3, ends=False)
f.box(C, 0, W, Y(97), Y(85), 0, .06)
f.row("stone", 0, W, .7, .25, Y(85), Y(75), 0, .14)
f.cornice("stone", 0, W, Y(75), H, .38, ends=False)
f.box("slate", 0, W, H, H + .05, -.34, .06)
# First floor pilasters with panels.
for a, b in ((143, 188), (248, 283), (343, 381), (443, 496)):
    p = h.rect(a + 5, b - 5, 420, 505)
    f.relief(C, p, 0, .03)
    f.box("stone", X(a), X(b), Y(411), Y(401), 0, .1)
for c in (262, 359):
    f.box("sash", X(c - 6), X(c + 6), Y(484), Y(466), 0, .09)
    f.box("iron", X(c - 5), X(c + 5), Y(466), Y(457), 0, .16)
# The flagpole.
f.m.beam("iron", f.at(X(312), Y(355), 0), f.at(X(290), Y(188), .75), .05, .05, f.normal)
# Board, lamps, black piers and awning.
bh = Y(558)
f.box(K, 0, W, bh, head, -.25, .1)
f.box(K, 0, W, head, head + .06, -.05, .14)
h.sign("THE VINTAGE HOUSE", X(160), X(440), Y(550), Y(522), .102, "sash", .17)
for a in (200, 410):
    f.box("iron", X(a - 8), X(a + 8), head + .06, head + .18, 0, .2)
flat = s.box(X(173), .08, X(220), 2.75)
w0 = s.box(X(227), .35, X(246), 2.75)
w1 = s.box(X(266), .45, X(324), 2.75)
door = s.box(X(330), .06, X(376), 2.75)
w2 = s.box(X(382), .75, X(470), 2.75)
h.face(K, DEEP, bh, [flat, w0, w1, door, w2])
h.door(flat, K, "wood", .45, -.28, frame=K, knob="gold")
h.door(door, K, K, .45, -.25, True, frame="wood", knob="gold")
for w, cols in ((w0, 1), (w1, 2), (w2, 2)):
    h.win(w, K, cols, 1, -.14, None, K, False, "clear")
f.box("sash", X(250), X(265), 0, 2.75, -.05, .09)
for a, b in ((127, 143), (478, 497)):
    f.box(K, X(a), X(b), 0, bh, 0, .11)
h.awning("green", .1, W - .1, bh, Y(568), .45, .22)
# Inside: walls of bottles and a counter.
h.goods(.4, 6.7, (1.1, 1.9), ("green", "gold", "wood", "sash"), 6, size=.32)
f.box("wood", 3.6, 5.2, .04, 1.0, -1.7, -1.2, (0,))
for x in (X(295), X(426)):
    f.box("wood", x - .45, x + .45, .04, .7, -.75, -.35, (0,))
    for k in range(2):
        f.box(("green", "gold")[k % 2], x - .31 + k * .5, x - .19 + k * .5, .7, 1.05, -.55, -.43, (0, 4))
h.j["chimneys"] = h.j["chimneys"][:1]
h.chimneys(C, H)
h.save()
