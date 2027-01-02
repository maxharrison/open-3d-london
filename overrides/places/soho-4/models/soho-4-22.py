from block import *
import letters

letters.GLYPHS["Ø"] = (.86, letters.arc(.43, .5, .43, .5, 0, 360, 12), [(.04, -.04), (.82, 1.04)])
B = "brick"
h = Block("22", BASE | {B: (0x7b6446, 0, .9), "stone": (0xbfc0bd, 0, .8), "in": (0xe8dcc0, 0, .8), "wood": (0x9a7b55, 0, .7),
                        "green": (0x3d5a2c, 0, .9), "black": (0x1c1d1f, .1, .5), "lamp": (0xffe2a0, 0, .4), "stone:screen": (0xd9d6ea, 0, .4)}, [(82, 390, 676, 225)], 9.8)
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = h.H, Y(522)
h.body(B, head, inner="in", floor="wood")
low = h.wins([(118, 165), (213, 260), (316, 366)], 413, 474)
up = h.wins([(120, 166), (214, 262), (317, 368)], 266, 338)
h.face(B, head, H, low + up)
h.glaze(low + up, B, 2, 3)
for w in low + up:
    x0, _, x1, y1 = w.bounds
    f.box("brick", x0 - .06, x1 + .06, y1, y1 + .16, 0, .025)
for a in (137, 235, 340):
    f.box("iron", X(a - 30), X(a + 30), Y(496), Y(488), 0, .14)
    for k in range(4):
        f.bump("green", X(a - 24 + 12 * k), Y(486 - 7 * (k % 2)), .17, .04, .1, 5)
f.box("stone", 0, W, H, H + .1, -.4, .06)
# Three dormers with plants.
for a, b in ((100, 166), (212, 274), (306, 372)):
    f.dormer("slate", (X(a) + X(b)) / 2, (X(b) - X(a)) * .3, H - .2, H + 1.45, -2.2, -.9, "slate", "flat", cols=2, rows=2)
    for k in range(2):
        f.bump("green", X(a + 14 + 18 * k), H + .3 + .1 * (k % 2), .28, -.55, .25, 5)
# The lantern on its arm.
f.box("iron", X(289) - .03, X(289) + .03, Y(470), Y(432), 0, .05)
f.lathe("iron", X(291), .06, [(.06, Y(432)), (.12, Y(406)), (.16, Y(403)), (.02, Y(392))], 6)
# Shop: flats door, two windows and the open shop door.
flat = s.box(X(94), .04, X(134), Y(568))
w1 = s.box(X(160), Y(662), X(256), Y(567))
door = s.box(X(282), .04, X(352), Y(567))
h.face("stone", DEEP, head, [flat, w1, door])
h.door(flat, "stone", "black", .4, frame="black")
for k in range(4):
    c = (X(94) + X(134)) / 2
    f.box("wood", c - .09, c + .09, .35 + .45 * k, .6 + .45 * k, -.2, -.185, (4,))
h.shopwin(w1, "stone", 1, "stone")
f.reveal("stone", door, -.16, 0)
f.surround("stone", door, .05, -.16, -.12, False)
f.box("stone", 0, W, Y(528), head + .04, 0, .1)
House.sign(h, "SAMSØE", X(112), X(218), Y(542) - .12, Y(542) + .12, .02, "black", .15)
House.sign(h, "SAMSØE", X(226), X(332), Y(542) - .12, Y(542) + .12, .02, "black", .15)
f.box("sash", X(355), X(385), Y(560), Y(522), 0, .13)
# Screen, figures of clothes, rail, table and shelves.
f.box("stone:screen", X(175), X(222), Y(652), Y(576), -.6, -.55)
for a in (233, 248):
    f.box("black", X(a) - .1, X(a) + .1, .9, 1.65, -1.0, -.85)
    f.box("iron", X(a) - .02, X(a) + .02, .05, .9, -.95, -.9)
f.box("iron", X(285), X(350), 1.65, 1.69, -2.3, -2.26)
for k in range(5):
    c = X(289 + 8 * k)
    f.box(("black", "sash", "wood")[k % 3], c - .05, c + .05, .8, 1.65, -2.38, -2.16, (0,))
h.goods(.5, 2.4, (1.0, 1.6), ("sash", "black", "wood"), 3)
f.box("wood", X(292), X(332), .45, .55, -1.4, -.9)
h.lights(.3, W - .3, head - .14, -1.2, 3)
h.save()
