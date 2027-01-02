from block import *

C, K, R, G = "stucco", "wood", "red", "green"
h = Block("152", BASE | {C: (0xd9ccb0, 0, .85), K: (0x2a211c, 0, .6), R: (0x7e2f28, 0, .7), G: (0x3f6633, 0, .8),
                         "lamp": (0xffd48a, 0, .4)}, [(135, 705, 749, 80)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(563)
h.body(C, head)
top = h.wins([(185, 395), (446, 668)], 118, 209)
tall = h.wins([(181, 239), (262, 393), (446, 583), (603, 669)], 268, 535)
h.face(C, head, H, top + tall)
h.glaze(top, C, 7, 1, None, d=-.24, wood="iron")
for w, n in zip(tall, (2, 4, 4, 2)):
    h.win(w, C, 2 if n == 2 else 2, 10, -.22, None, "iron", False)
    x0, y0, x1, y1 = w.bounds
    for k in (1, 3) if n == 4 else ():
        f.box("iron", x0 + (x1 - x0) * k / 4 - .02, x0 + (x1 - x0) * k / 4 + .02, y0, y1, -.22, -.18)
    for q in (.32, .66):
        f.box("iron", x0, x1, y0 + (y1 - y0) * q - .06, y0 + (y1 - y0) * q + .06, -.22, -.16)
for a, b in ((180, 400), (440, 674)):
    f.box("stone", X(a), X(b), Y(216), Y(209), 0, .09, (4,))
    f.box("iron", X(a) + .1, X(b) - .1, Y(126), Y(116), -.22, -.1)
f.box(C, X(413), X(420), head, H, 0, .03, (4,))
h.parapet(C, H)
# Planters with hedges.
for a, b in ((160, 385), (444, 675)):
    f.box("iron", X(a), X(b), Y(563), Y(548), .02, .14)
    for k in range(13):
        f.bump(G, X(a) + (k + .5) * (X(b) - X(a)) / 13, Y(545) + .09 * (k % 3), .3, .06, .13, 5)
# Ground floor: pale piers, the side door and the open bar.
side = s.box(X(190), .04, X(238), Y(585))
bar = [s.box(X(a), Y(b), X(c), Y(605)) for a, b, c in ((333, 700, 432), (447, 700, 575))]
door = s.box(X(590), .04, X(650), Y(605))
last = s.box(X(662), Y(700), X(698), Y(605))
h.face(C, DEEP, head, [side, door, last, *bar, s.box(X(278), 0, X(705), Y(588))])
h.face(K, DEEP, Y(588), [side, door, last, *bar, s.box(0, DEEP, X(278), Y(588))], -.004)
h.door(side, C, "iron", .45, -.35, False, "iron")
for w in bar:
    h.win(w, K, 3, 1, -.18, None, K, False, "clear")
h.win(last, K, 1, 1, -.18, None, K, False, "clear")
h.door(door, K, K, .0, -.3, True, K)
f.box(C, X(240), X(276), 0, head, 0, .07, (4,))
f.box("stone", X(135), X(178), 0, head, 0, .06, (4,))
f.box("sash", X(152), X(168), Y(610), Y(580), .06, .08)
# The board and the striped awning.
f.box("sash", X(278), X(705), Y(586), head, 0, .08)
f.box("iron", X(278), X(705), head, head + .06, 0, .12)
h.sign("CAHOOTS TICKET HALL", X(380), X(610), Y(582), Y(567), .07, "iron", .15)
h.awning(R, X(328), X(700), Y(589), Y(603), .55, .18, "sash", 24)
h.sign("CAHOOTS", X(645), X(695), Y(603) - .17, Y(603) + .01, .552, "sash", .15) if False else None
for a in (350, 680):
    f.bump("lamp", X(a), Y(620), .15, .03, .12, 6)
h.goods(5.3, 8.4, (1.4, 1.9), (R, "stone", "lamp", "sash"), 9)
h.counter(5.4, 8.2, K, K)
for x in (4.2, 6.2, 7.8):
    h.cafe(x, -.9, K)
h.lights(4.0, 10.2, head - .45, -1.0, 5)
h.save()
