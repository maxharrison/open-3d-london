from block import *
B, D, IN = "brick", "stucco:dark", "stucco:in"
H = 13.6
h = Block("48", BASE | {B: (0x816d46, 0, .9), D: (0x3f464c, 0, .85), IN: (0xcdbfa0, 0, .8), "sash:black": (0x17181b, 0, .5),
                        "wood": (0x6e4a2c, 0, .7), "lamp": (0xffd080, 0, .4)}, [(124, 433, 575, 575 - 50 * H)], H)
head = 3.5
h.body(B, head, inner=IN, floor="wood")
f, X, Y, W = h.f, h.X, h.Y, h.W
cols = ((172, 222), (253, 300), (334, 383))
ups = [w for y0, y1 in ((278, 374), (116, 212), (-32, 42)) for w in h.wins(cols, y0, y1)]
floor = Y(380)
h.face(B, floor, H, ups)
for w in ups:
    h.win(w, B, 3, 4 if w.bounds[3] < 10 else 2, -.16, "stone")
    x0, _, x1, y1 = w.bounds
    f.box("wood", x0, x1, y1, y1 + .22, 0, .012, (4,))
door = s.box(X(145), .05, X(190), Y(447))
wins = h.wins([(243, 291), (323, 369)], 447, 538)
h.face(D, DEEP, floor, [door] + wins, .02)
h.door(door, D, "sash:black", .45)
for w in wins:
    h.win(w, D, 3, 4, -.16, "sash", "sash", False, "clear")
    f.surround("sash", w, .06, .02, .05, False)
f.box(D, 0, W, floor - .08, floor + .05, 0, .08)
f.box(D, 0, W, 0, .22, .02, .06)
f.lathe("sash", X(142), .08, [(.14, Y(410)), (.14, Y(396))], 8)
f.box("sash", X(383), X(402), Y(440), Y(430), .02, .13)
f.box("iron", X(437) - .1, W - .02, .1, H - .3, .03, .11)
h.cafe(X(266), -1.0); h.cafe(X(346), -1.2)
h.goods(1.6, 5.4, (1.5, 2.0), ("sash", "wood", "sash:black"), 6)
h.lights(1.5, 5.5, 2.7, -.9, 2)
h.parapet(B, H)
f.cornice(B, 0, W, H - .25, H - .02, .1, ends=False)
h.save()
