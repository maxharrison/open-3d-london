from block import *

B, S, IN = "brick", "stone", "stucco:in"
D = "sash:black"
h = Block("97", BASE | {B: (0x66443a, 0, .9), "brick:dark": (0x4a302a, 0, .9), IN: (0xb89470, 0, .8), D: (0x17181b, 0, .5),
                        "wood": (0x6a4426, 0, .7), "lamp": (0xffc060, 0, .4)}, [(320, 643, 715, -40)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(465)
h.body(B, head, inner=IN, floor="wood")
cols = [(380, 455), (505, 580)]
ups = [h.rect(a, b, y0, y1) for y0, y1 in ((308, 428), (88, 218)) for a, b in cols]
h.face(B, head, H, ups)
for w in ups:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 2, 2, -.16, S)
    f.box("sash", x0, x1, (y0 + y1) / 2 - .04, (y0 + y1) / 2 + .04, -.15, -.11, (4,))
    f.relief("sash", w.buffer(.06, join_style="mitre").difference(w), 0, .02)
    f.box("brick:dark", x0 - .1, x1 + .1, y1 + .06, y1 + .28, 0, .02, (4,))
# The white panels between the two floors.
for a, b in cols:
    p = h.rect(a + 2, b - 2, 232, 296)
    f.relief("sash", p, 0, .05)
    f.relief(S, p.buffer(-.1, join_style="mitre"), .055, .055, "none")
h.parapet(B, H, S)
f.cornice("brick:dark", 0, W, H - .45, H - .05, .2, ends=False)
# Black shop with its door at the left.
door = s.box(X(370), .05, X(420), Y(528))
win = s.box(X(442), .6, X(620), Y(528))
h.face(D, DEEP, head, [door, win])
h.door(door, D, D, .45, -.5, True, D)
h.shopwin(win, D, 4, D)
f.cornice(D, 0, W, Y(470), Y(452), .14, ends=False)
h.sign("CHEEMC", X(365), X(505), Y(505), Y(482), .03, "sash", .19)
h.sign("KOREAN RESTAURANT & KARAOKE", X(363), X(510), Y(520), Y(510), .03, "sash", .14) if False else None
for a, b in ((324, 360), (626, 640)):
    f.box(D, X(a), X(b), 0, Y(470), 0, .07)
f.box("sash", X(322), X(420), Y(522), Y(500), .05, .1) if False else None
h.cafe(X(480), -.9)
h.cafe(X(570), -.9)
h.counter(X(450), X(600), d=-2.3)
h.goods(X(450), X(600), (1.5, 2.0), ("wood", S, "lamp"), 6)
h.lights(X(450), X(600), head - .3, -.9, 3)
f.box("iron", X(345), X(362), Y(460), Y(435), .02, .12)
h.chimneys(B, H)
h.save()
