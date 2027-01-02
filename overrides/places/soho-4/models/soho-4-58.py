from util_h4 import *

C, K, IN = "stucco", "brick:black", "stucco:in"
h = start("58", {C: (0xd9d4c6, 0, .85), "stone:shade": (0x9c978a, 0, .85), K: (0x24211f, 0, .5), IN: (0xb88a58, 0, .8), "iron": (0x1b1d1f, .3, .5),
                 "wood": (0x5a3a26, 0, .7), "gold": (0xd0b478, .2, .4), "red": (0x8c2c28, 0, .6)}, (137, 343, 702, 198), 12.7)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(549)
h.body(C, head, inner=IN, floor="wood")
mids = [px(h, 205, 265, 478, 549), px(h, 205, 265, 370, 437)]
slots = [px(h, a, b, c, d) for c, d in ((478, 549), (370, 437)) for a, b in ((163, 177), (296, 306))]
tops = [px(h, 166, 182, 250, 288), px(h, 208, 275, 253, 297), px(h, 302, 320, 252, 292)]
bays = [px(h, 203, 268, 353, 549), px(h, 161, 180, 353, 549), px(h, 293, 310, 353, 549)]
h.face(C, head, H, bays + tops)
for b in bays:
    f.reveal(C, b, -.28, 0)
    f.relief(C, b.difference(s.union_all(mids + slots)), -.28, -.28, "none")
for w, cols, rows in [(m, 6, 5) for m in mids] + [(q, 2, 6) for q in slots]:
    h.win(w, C, cols, rows, -.4, None, "iron")
    x0, y0, x1, _ = w.bounds
    f.box(C, x0 - .03, x1 + .03, y0 - .08, y0, -.3, -.2, (0, 4))
for w in tops:
    h.win(w, C, 1, 1, -.12, None)
    sill(h, w, C, .05)
f.box("iron", 0, W, H - .02, H + .09, -.4, .08)
# The curved hood over the middle.
xs = np.linspace(147, 345, 25)
rise = lambda p: 322 - 22 * max(0, np.cos((p - 246) / 60 * np.pi / 2)) ** 1.5 if abs(p - 246) < 60 else 315
top = [(X(p), Y(rise(p) - 7)) for p in xs]
low = [(X(p), Y(rise(p) + 6)) for p in xs]
f.relief(C, s.Polygon(top + low[::-1]).intersection(s.box(0, 0, W, 99)), 0, .15)
f.box(C, 0, W, Y(345), Y(321), 0, .06)
f.box("iron", X(339), X(343), head, Y(305), .08, .12)
f.relief("stone:shade", s.Polygon(low + [(x, y - .12) for x, y in low[::-1]]).intersection(s.box(0, 0, W, 99)), .02, .06)
# The black brick ground floor.
door = s.box(X(151), .05, X(184), Y(618))
win = s.box(X(202), .55, X(268), Y(612))
door2 = s.box(X(285), .05, X(319), Y(618))
small = [px(h, 163, 179, 585, 606), px(h, 294, 309, 585, 606)]
h.face(K, DEEP, head, [door, win, door2] + small)
h.door(door, K, "wood", .35, -.22, True, "wood")
h.door(door2, K, "iron", .3)
h.shopwin(win, K, 3, "iron")
for w in small:
    h.win(w, K, 2, 2, -.14, None, "iron")
f.box(K, 0, W, head - .1, head + .04, 0, .06)
for a in (.35, .8, 1.25, 1.7, 2.15, 2.6):
    f.box("iron", 0, X(149), a, a + .025, 0, .02, (0, 1, 3, 5, 4))
    f.box("iron", X(321), W, a, a + .025, 0, .02, (0, 1, 3, 5, 4))
f.box("iron", X(200), X(270), Y(612), Y(588), 0, .06)
f.box("iron", X(202), X(268), .1, .55, 0, .05, (0,))
for a in (214, 243):
    f.box("stone", X(a), X(a + 16), .15, .75, .05, .1)
    f.box("iron", X(a + 2), X(a + 14), .2, .7, .1, .11)
f.box("sash", X(140), X(149), Y(662), Y(640), 0, .06)
h.counter(X(200), X(270), "wood", "iron", -1.5)
h.goods(1.0, 4.6, (1.35, 1.75, 2.15), ("sash", "gold", "red", "wood"), 11)
h.lights(1.0, 5.0, 2.45, -.8, 4)
h.cafe(4.9, -.8)
h.save()
