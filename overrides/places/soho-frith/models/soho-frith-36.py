from common_low2 import *

B, K, IN = "brick", "stucco", "stucco:in"
h = House("36", BASE | {B: (0x69483c, 0, .9), K: (0x18191b, .1, .55), "red": (0xe0382c, 0, .5), IN: (0xcdb28a, 0, .8),
                        "wood": (0x8a6038, 0, .7), "orange": (0xf0a030, 0, .5)}, (153, 525, 850, 95, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(100), Y(645)
h.shell(B, head, H, inner=IN, floor="wood")
wins = [h.rect(a, b, y0, y1) for y0, y1 in ((165, 248), (332, 419), (503, 630)) for a, b in ((215, 297), (374, 457))]
h.face(B, head, H, wins)
for w in wins:
    h.win(w, B, 2, 2)
    x0, y0, x1, y1 = w.bounds
    f.box(B, x0 - .08, x1 + .08, y1, y1 + .2, 0, .02)
    if y0 < 6:
        for k in range(1, 9):
            x = x0 + k * (x1 - x0) / 9
            f.box("sash", x - .02, x + .02, y0 + .05, y1 - .05, -.12, -.11, (0, 1, 4))
for a, b, y in ((153, 170, 82), (418, 455, 62), (492, 525, 65)):
    f.box(B, X(a), X(b), H, Y(y), -.4, 0)
h.parapet(B, H)
h.chimneys(B, H)
win = s.box(X(215), .06, X(258), Y(738))
door = s.box(X(264), .03, X(312), Y(738))
win2 = s.box(X(316), .45, X(410), Y(738))
flat = s.box(X(421), .03, X(456), Y(765))
h.face(K, DEEP, head, [win, door, win2, flat])
h.win(win, K, 1, 1, -.16, None, "iron", False, "clear")
h.win(win2, K, 2, 1, -.16, None, "iron", False, "clear")
h.door(door, K, K, .35, -.22, True, "iron")
h.door(flat, K, "slate", .3, -.2, True, "slate")
f.box(K, 0, W, Y(712), Y(648), 0, .1)
h.sign("YAKINIKU LIKE", X(220), X(470), Y(681), Y(663), .11, "sash", .17)
f.box("iron", X(158), X(189), Y(798), Y(735), 0, .06)
f.box("stone", X(162), X(185), Y(794), Y(740), .06, .065, (4,))
for y0, y1, m in ((737, 765, "orange"), (768, 782, "red")):
    p = h.rect(370, 406, y0, y1)
    f.relief(m, p.difference(p.buffer(-.05, join_style="mitre")), -.12, -.1, "none")
f.box("iron", X(200), X(230), Y(708), Y(682), .1, .13)
h.goods(1.0, W - .5, (1.6, 2.1), ("sash", "red", "wood"), 7)
for c in (1.2, 3.2, 4.4):
    h.table(c, -1.0)
h.save()
