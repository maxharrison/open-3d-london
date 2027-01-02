from block import *
B, P, IN = "brick:red", "stucco", "stucco:in"
H = 13.2
h = Block("49", BASE | {B: (0x974c34, 0, .9), P: (0x9c9f8a, 0, .8), IN: (0xc9a87c, 0, .8), "sash:white": (0xeceae4, 0, .7), "green": (0x47682c, 0, .9),
                        "green:dark": (0x35502a, 0, .9), "wood": (0x5e3e28, 0, .7), "lamp": (0xffc060, 0, .4)}, [(153, 428, 795, 170)], H)
T = "sash:white"
head = 3.5
h.body(B, head, inner=IN, floor="wood")
f, X, Y, W = h.f, h.X, h.Y, h.W
ups = [h.rect(203, 383, 488, 578), h.rect(205, 385, 348, 428), h.rect(207, 383, 214, 292)]
floor = Y(590)
h.face(B, floor, H, ups)
for w in ups:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 6, 1, -.16, None, "sash", False)
    f.box("sash", x0, x1, y1 - .45, y1 - .38, -.16, -.12)
    f.box(T, x0 - .45, x0, y0, y1 + .16, 0, .05, (4,))
    f.box(T, x1, x1 + .45, y0, y1 + .16, 0, .05, (4,))
    f.box(T, x0, x1, y1, y1 + .36, 0, .06, (4,))
    f.box(T, x0 - .6, x1 + .6, y1 + .36, y1 + .48, 0, .13, (4,))
    f.box(T, x0 - .5, x1 + .5, y0 - .14, y0, 0, .11, (4,))
    f.box(T, (x0 + x1) / 2 - .14, (x0 + x1) / 2 + .14, y1 + .3, y1 + .68, 0, .1, (4,))
    for k in range(3):
        y = y0 + k * (y1 - y0) / 3 + .08
        for a, b in ((x0 - .62, x0 - .45), (x1 + .45, x1 + .62)):
            f.box(T, a, b, y, y + .3, 0, .05, (4, 0))
f.box(T, 0, W, Y(435), Y(428), 0, .05)
f.box(T, 0, W, Y(296), Y(288), 0, .05)
door = s.box(X(176), .05, X(218), Y(660))
wins = h.wins([(230, 312), (322, 405)], 657, 773)
h.face(P, DEEP, floor, [door] + wins, .02)
h.door(door, P, P, .6, -.18, False, "sash")
for w in wins:
    h.shopwin(w, P, 1, P)
    x0, y0, x1, y1 = w.bounds
    f.box(P, x0, x1, y1 - .4, y1 - .34, -.16, -.12)
    f.box(P, x0 + .1, x1 - .1, .1, y0 - .1, .02, .05, (4,))
f.box(P, 0, W, Y(655), Y(590), .02, .06)
f.cornice(P, 0, W, Y(645), Y(630), .13, ends=False)
for a, b in ((153, 170), (408, 428)):
    f.box(P, X(a), X(b), 0, Y(640), 0, .08)
    f.box(P, X(a) - .02, X(b) + .02, Y(640), Y(592), 0, .13)
f.box("green:dark", X(165), X(410), Y(600), Y(578), .02, .14)
for k in range(12):
    x = X(165) + (k + .5) * (X(410) - X(165)) / 12
    f.bump("green" if k % 2 else "green:dark", x, Y(575), .24, .03, .11, 4)
    f.bump("green:dark" if k % 2 else "green", x, Y(605 + 8 * (k % 3)), .3, .06, .08, 4)
for a in (162, 402):
    h.lamp(a, 632)
f.box("iron", X(307), X(315), Y(678), Y(655), .03, .13)
f.box("wood", X(180), X(214), 2.2, 2.6, -.17, -.15)
for a in (270, 362):
    h.table(X(a), -1.1)
h.goods(2.2, 5.6, (1.6,), ("sash:white", "wood", "green"), 4)
h.lights(2.0, 5.8, 2.4, -.8, 2)
h.parapet(B, H)
h.save()
