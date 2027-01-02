from row_h6 import *

h = house("120", (85, 345, 738, 60), 12.65, {"sash:grey": (0x686d72, 0, .6), "stone:fascia": (0xb9b6ac, 0, .8)})
f, X, Y, W = h.f, h.X, h.Y, h.W
G = "sash:grey"
side = s.box(X(112), .05, X(150), Y(570))
win = s.box(X(162), Y(688), X(274), Y(572))
door = s.box(X(285), .05, X(323), Y(575))
upper(h, [(151, 198), (249, 298)], [(412, 507), (262, 355), (135, 213)], [side, win, door], 560)
h.door(side, B, DARK, .5, -.2, True, G)
h.door(door, B, DARK, .35, -.2, False, G)
h.win(win, B, 4, 3, -.14, None, G, False, "clear")
f.box(G, 0, W, Y(575), Y(545), 0, .06)
f.box("stone:fascia", 0, W, Y(545), Y(522), 0, .13)
for a, b in ((85, 112), (150, 162), (274, 285), (323, 345)):
    f.box(G, X(a), X(b), 0, Y(575), 0, .06)
f.box(G, X(162), X(274), 0, Y(688), 0, .04)
for a, b in ((168, 198), (204, 234), (240, 270)):
    p = s.box(X(a), Y(727), X(b), Y(698))
    f.relief(G, p.difference(p.buffer(-.04, join_style="mitre")), .04, .06)
h.sign("13", X(289), X(319), Y(602), Y(582), -.14, "sash", .17)
h.goods(.5, 4.0, (1.2, 1.8), ("wood", "sash", DARK), 6)
h.cafe(2.2, -1.3)
h.lights(.4, W - .4, Y(560) - .15)
h.save()
