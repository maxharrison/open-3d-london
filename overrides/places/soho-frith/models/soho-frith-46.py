from common_low2 import *

C, K, IN = "brick", "stucco:dark", "stucco:in"
h = House("46", BASE | {C: (0xece8d8, 0, .88), K: (0x2b2e31, .1, .7), "stucco": (0x6e6650, 0, .7), IN: (0xcdb28a, 0, .8),
                        "wood": (0xb98a4a, 0, .7), "green": (0x4e5c58, 0, .6)}, (135, 478, 850, 128, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(128), Y(642)
h.shell(C, head, H, inner=IN, floor="wood")
wins = []
for y0, y1, xs in ((196, 268, (178, 282, 387)), (334, 425, (180, 284, 389)), (508, 621, (181, 287, 393))):
    for a in xs:
        wins.append(f.opening(X(a + 25), X(a + 50) - X(a + 25), Y(y1), Y(y0) + .0, False).union(
            s.Polygon([(X(a), Y(y0) - .01), (X(a + 25), Y(y0) + .1), (X(a + 50), Y(y0) - .01)])))
h.face(C, head, H, wins)
for i, w in enumerate(wins):
    h.win(w, C, 3, 2 if i < 6 else 3, -.14, "stone", "sash" if i < 6 else "iron", False)
f.box(C, 0, W, Y(433), Y(428), 0, .08)
f.row(C, 0, W, .65, .25, Y(442), Y(433), 0, .07)
f.box("stone", 0, W, H, H + .07, -.34, .05)
for a, b in ((180, 226), (279, 326), (377, 424)):
    c, half = (X(a) + X(b)) / 2, (X(b) - X(a)) / 2
    f.box(C, c - half, c + half, H - .3, Y(100), -1.6, -.6, (0,))
    f.box("glass", c - half + .12, c + half - .12, H + .1, Y(104), -.6, -.58, (4,))
    for k in (-.17, .17):
        f.box("sash", c + k - .02, c + k + .02, H + .1, Y(104), -.58, -.56, (0, 1, 4))
    f.box("slate", c - half - .1, c + half + .1, Y(100), Y(91), -1.7, -.5)
h.prism("slate", h.slab(1.2, 9.0), H - .35, h.j["roofs"][0]["height"] + .1)
# Flats door with its number, and the shop.
flat = s.box(X(161), .03, X(211), Y(705))
win = s.box(X(236), .5, X(392), Y(718))
door = s.box(X(398), .03, X(455), Y(718))
h.face("stucco", DEEP, head, [flat, win, door])
f.box(K, 0, X(213), 0, flat.bounds[1] + .0 if False else .03, 0, .05)
for a, b, y0, y1 in ((135, 161, 645, 850), (211, 214, 645, 850), (161, 211, 645, 703)):
    f.box(K, X(a), X(b), Y(y1), Y(y0), 0, .04)
h.door(flat, K, "green", .45, -.18, False, "green")
h.sign("32", X(158), X(205), Y(682), Y(657), .042, "sash", .14)
h.win(win, "stucco", 3, 1, -.16, None, "wood", False, "clear")
h.door(door, "stucco", "wood", .4, -.22, True, "wood")
f.box("stucco", X(214), W, Y(686), Y(648), 0, .06)
f.box("wood", X(262), X(455), Y(686), Y(653), .06, .09)
h.sign("DOZO", X(285), X(432), Y(680), Y(659), .092, "iron", .14)
h.awning(K, X(213), X(478), Y(690), Y(705), .7, .2)
h.sign("DOZO", X(222), X(285), Y(705) - .17, Y(705) - .03, .71, "sash", .13)
f.medallion("iron", X(488), Y(665), X(488) - X(470), .0, .1) if False else None
f.relief("iron", s.Point(W - .26, Y(665)).buffer(.26, quad_segs=3), .02, .14)
f.relief("stone", s.Point(W - .26, Y(665)).buffer(.2, quad_segs=3), .14, .145, "none")
h.goods(1.8, W - .3, (1.6, 2.1), ("sash", "green", "wood"), 4)
for c in ():
    h.table(c, -.8)
h.save()
