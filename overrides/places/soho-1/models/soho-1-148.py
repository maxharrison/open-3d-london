from mine_h7 import *
h = start("148", {"stucco": (0xe4e3df, 0, .85), "grey": (0x45474a, 0, .6), "green": (0x1f3a2e, 0, .6), "gold": (0xc9b678, .3, .4)}, (147, 497, 750, -80), 12.9)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
C = "stucco"
head = Y(522)
h.shell(C, head, H, floor="wood")
ups = h.wins([(209, 271), (314, 376), (420, 481)], 18, 115) + h.wins([(212, 276), (317, 381), (423, 488)], 190, 298) + h.wins([(217, 281), (320, 385), (427, 491)], 372, 494)
h.face(C, head, H, ups)
sash(h, ups, C, 2, 2, "grey", "stone")
for w in ups:
    f.surround("grey", w, .07, 0, .03, False)
for y in (160, 348):
    f.relief("stone", s.Point(X(308), Y(y)).buffer(.14, quad_segs=2), .03, .04)
h.parapet(C, H)
win = s.box(X(192), .6, X(378), Y(590))
door = s.box(X(385), .02, X(428), Y(590))
side = s.box(X(436), .02, X(490), Y(590))
h.face("dark", DEEP, head, [win, door, side])
h.shopwin(win, "dark", 4, "green", 1)
h.door(door, "dark", "green", .45, glazed=True, frame="dark")
h.door(side, "dark", "dark", .45, frame="dark")
top = s.box(X(190), Y(585), X(428), Y(562))
f.relief("glass", top, .01, .01, "none")
for k in range(9):
    x = X(190) + k * (X(428) - X(190)) / 8
    f.box("green", x - .03, x + .03, Y(585), Y(562), 0, .04, (0, 1, 4))
board(h, "green", .02, W - .02, Y(558), Y(524), "LAXSA", "gold", .09, .34)
f.cornice("dark", 0, W, Y(524), Y(512), .14, ends=False)
for x in (195, 270, 340, 420, 490):
    f.box("sash", X(x) - .09, X(x) + .09, Y(497), Y(490), 0, .14)
    f.box("iron", X(x) - .02, X(x) + .02, Y(512), Y(497), 0, .06, (4,))
h.counter(X(340), X(376), "stone", "wood", -1.9)
room(h, X(195), X(375), 5, (1.6, 2.1), 3)
h.save()
