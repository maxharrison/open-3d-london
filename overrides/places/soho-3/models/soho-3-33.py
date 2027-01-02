from util_h3 import *

B, D = "brick", "sash:dark"
h = House("33", BASE | {B: (0x8a7253, 0, .9), D: (0x17242a, .1, .5), "red": (0x9a2f45, 0, .8), "green": (0x3d5a34, 0, .8),
                        "wood": (0x8a5a30, 0, .7), "in": (0xd9b98a, 0, .8), "lamp": (0xffc060, 0, .4)}, (55, 392, 800, 18, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(18), Y(550)
h.shell(B, head, H, floor="wood")
rows = [(87, 178, 120, 192, 255, 325), (243, 355, 122, 192, 256, 328), (452, 543, 128, 193, 261, 326)]
wins = [h.rect(a, b, y0, y1) for y0, y1, *x in rows for a, b in (x[:2], x[2:])]
h.face(B, head, H, wins)
for i, w in enumerate(wins):
    h.win(w, B, 1, 2, -.13, "stone")
    h.lintel("brick:dark" if False else B, w, .2, .025, .06)
f.box("stone", X(64), X(392), Y(415), Y(398), 0, .05)
f.box("stone", 0, W, H, H + .08, -.3, .05)
# Drain pipe with its head.
f.box("iron", X(62), X(68), head, Y(70), 0, .09)
f.box("iron", X(58), X(76), Y(78), Y(60), 0, .12)
# Shop front: the gate of Smiths Court stays shut wall, the bow window of the shop is on the right.
shop = s.box(X(222), .45, X(362), 2.75)
door = s.box(X(128), .05, X(196), 2.75)
h.face(D, DEEP, head, [shop, door])
h.door(door, D, D, .45, -.22, True, D)
f.reveal(D, shop, -.16, 0)
bow(f, D, X(222), X(362), .45, 2.75, .14, -.15, .4, 4, 3)
for a, b in ((72, 88), (108, 124), (200, 216), (366, 388)):
    f.box(D, X(a), X(b), 0, 3.05, 0, .07)
    f.box(D, X(a) - .03, X(b) + .03, 0, .25, .07, .09)
f.box("sash", X(91), X(105), Y(770), Y(670), 0, .02)
for k in range(8):
    f.box("stone", X(94), X(102), Y(680 + k * 11), Y(674 + k * 11), .02, .03, (0, 1, 3, 4, 5))
# Board, its cornice and the window boxes.
f.box(D, 0, W, 3.05, head - .05, 0, .1)
f.box(D, 0, W, head - .1, head, .1, .18)
for k in range(13):
    c = (k + .5) * W / 13
    f.bump("red" if k % 3 else "green", c, head + .18 + .05 * (k % 2), .24, .06, .14, 5)
    if k % 2:
        f.bump("green", c + .2, head + .08, .18, .12, .1, 4)
for x in (X(78), X(380)):
    f.bump("red", x, 2.75, .27, .14, .12, 5)
    f.bump("green", x, 2.55, .19, .14, .1, 4)
h.goods(1.7, W - .3, (.9, 1.5, 2.05), ("wood", "lamp", "sash", "red"), 7)
h.table((X(222) + X(362)) / 2, -1.1)
h.save()
