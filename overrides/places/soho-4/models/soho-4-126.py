from util_h7 import *

C, IN = "stucco", "stucco:in"
h = Block("126", BASE | {C: (0xe2e0da, 0, .85), IN: (0xd0b088, 0, .8), "sash:blue": (0x2a62c0, 0, .6), "sash:dark": (0x1a2440, 0, .6),
                         "wood": (0x7a5232, 0, .7), "red": (0xb0332c, 0, .6), "green": (0x3e6b35, 0, .8), "lamp": (0xffc060, 0, .4)},
          [(137, 392, 800, 198)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(625)
h.body(C, head, inner=IN, floor="wood")
rows = [(249, 309), (366, 442), (512, 595)]
ups = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in ((182, 233), (289, 340))]
shop = [s.box(X(178), .5, X(262), Y(640)), s.box(X(318), .5, X(378), Y(640))]
door = s.box(X(270), .05, X(310), Y(640))
h.face(C, DEEP, H, ups + shop + [door])
for i, w in enumerate(ups):
    h.win(w, C, 2 if i < 4 else 3, 2 if i < 4 else 4, -.16, "stone")
    x0, y0, x1, y1 = w.bounds
    f.box(C, x0 - .06, x1 + .06, y1, y1 + .12, 0, .025, (4,))
f.box("stone", 0, W, H - .1, H + .04, 0, .06, (4,))
h.parapet(C, H, "slate")
for w in shop:
    h.shopwin(w, C, 3, "sash:dark", 2)
h.door(door, C, "sash:blue", .35, glazed=True, frame="sash:dark")
f.box("sash:dark", 0, W, 0, .45, 0, .04, (4,)) if False else None
f.box("sash:dark", 0, X(176), 0, Y(625), 0, .05, (4,))
f.box("sash:dark", X(380), W, 0, Y(625), 0, .05, (4,))
f.box("sash:dark", 0, W, Y(625), Y(603), 0, .1)
for a in (127, 397):
    x = min(max(X(a), .12), W - .12)
    f.box("sash:blue", x - .12, x + .12, Y(630), Y(603), .1, .14, (4,))
for a in (156, 364):
    f.box("iron", X(a) - .13, X(a) + .13, Y(603), Y(592), 0, .14)
h.awning("sash:blue", 0, W, Y(626), Y(675), 1.25, .36, "sash", 22)
h.sign("GREAT BRITISH FISH & CHIPS", .35, W - .35, Y(675) - .29, Y(675) - .07, 1.258, "sash", .16)
f.box("red", W / 2 - .8, W / 2 + .8, Y(656), Y(648), .0, .02) if False else None
x = W - .12
f.box("iron", x - .02, x + .02, Y(505), Y(500), 0, .6)
f.box("sash", x - .04, x + .04, Y(565), Y(505), .15, .6)
f.box("sash:blue", x - .05, x + .05, Y(592), Y(568), .15, .6)
room(h, .2, W - .2)
h.cafe(1.1, -.85)
h.cafe(3.3, -1.1)
h.save()
