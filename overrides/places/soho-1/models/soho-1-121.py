from meard_x1 import *

P = "sash:red"
h = Terrace("121", .95, {P: (0x8a2422, 0, .6), "wood": (0x7a5a40, 0, .7)})
f, W = h.f, h.W
bays = (.95, 2.65, 4.4)
TOP = 3.35
# The red shopfront: the door to the flats, the shop door and the window with small panes.
flat, shop, win = s.box(.48, .08, 1.28, 2.85), s.box(1.5, .08, 2.3, 2.85), s.box(2.45, .95, 5.1, 2.95)
h.face(P, DEEP, TOP, [flat, shop, win])
h.door(flat, P, P, .5, -.14, frame=P)
for a in (.66, .94):
    f.relief("glass", s.box(a, 1.75, a + .17, 2.2), -.1, -.1, "none")
h.door(shop, P, P, .5, -.14, True, P)
f.box(P, 1.88, 1.92, .5, 2.4, -.14, -.1, (0, 1, 4))
h.shopwin(win, P, 5, P, 3)
f.box(P, 2.4, 5.15, .85, .95, -.05, .13, (4,))
for a, b in ((0, .4), (1.34, 1.44), (5.2, W)):
    f.box(P, a, b, 0, TOP - .4, 0, .06, (4,))
f.cornice("iron", 0, W, TOP, TOP + .18, .2, ends=False)
# Inside: shelves, a table and lights.
h.goods(2.5, 5.2, (1.2, 1.7), ("sash", "stone", "wood"), 6)
h.cafe(3.7, -1.1)
h.finish(11.6, bays, [s.box(0, DEEP, W, TOP)], head=TOP + .05, low=TOP)
