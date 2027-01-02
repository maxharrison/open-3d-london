from common import *

B, R, C, Q = "brick", "brick:red", "stucco", "brick:base"
h = House("03", BASE | {B: (0x766a61, 0, .9), R: (0x81503e, 0, .9), Q: (0x3a322f, 0, .8), C: (0xe6e0cc, 0, .85), "wood": (0x5a3222, 0, .7)},
          (185, 911, 800, 5, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head, split = Y(5), Y(590), X(812)
h.shell(B, head, H, floor="wood")
cols = [(270, 360), (640, 733)]
rows = [(622, 745), (418, 547), (215, 346), (68, 146)]
wins = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in cols]
mid = [h.rect(468, 536, 432, 546), h.rect(462, 533, 240, 347), h.rect(462, 533, 68, 146)]
narrow = [h.rect(837, 897, y0, y1) for y0, y1 in ((430, 550), (235, 350))]
door = h.rect(452, 560, 655, 800)
side = f.opening((X(837) + X(900)) / 2, (X(900) - X(837)) / 2, .05, Y(640), True, 6)
holes = wins + mid + narrow + [door, side]
h.face(B, Y(690), H, holes)
h.face(Q, DEEP, Y(690), holes)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    if y1 < Y(160):
        f.box(R, x0 - .17, x0, y0, y1, 0, .012)
        f.box(R, x1, x1 + .17, y0, y1, 0, .012)
    h.win(w, B, 3, 2, -.12, "stone")
for a, b in ((258, 374), (628, 746)):
    for y0, y1 in ((605, 622), (400, 418), (348, 400), (200, 215)):
        f.box(R, X(a), X(b), Y(y1), Y(y0), 0, .015)
    for e in (a, b - 11):
        f.box(R, X(e), X(e + 11), Y(750), Y(622), 0, .014)
        f.box(R, X(e), X(e + 11), Y(548), Y(418), 0, .014)
for w in mid + narrow:
    h.win(w, B, 3, 2, -.1, None)
for w in narrow:
    f.surround("sash", w, .09, 0, .04)
# The white stone middle over the door.
for a, b, y0, y1, win in ((432, 572, 380, 578, mid[0]), (438, 560, 195, 378, mid[1])):
    f.relief(C, h.rect(a, b, y0, y1).difference(win), -.02, .07)
f.surround("sash", mid[2], .09, 0, .04)
f.box(C, X(448), X(552), Y(408), Y(392), .07, .13)
for a, b, c, r in ((466, 486, 360, .17), (495, 525, 372, .25), (535, 552, 383, .13)):
    f.bump("stone", X((a + b) / 2), Y(c), r, .07, .08, 6)
f.beam("stone", (X(470), Y(385)), (X(548), Y(382)), .18, .1, .1)
f.relief(C, h.rect(425, 586, 608, 800).difference(door), -.02, .06)
f.box(C, X(398), X(616), Y(600), Y(578), 0, .14)
f.box("iron", X(385), X(420), Y(712), Y(683), 0, .03)
f.reveal(C, door, -.5, 0)
f.box("wood", X(452), X(560), .04, Y(655), -.52, -.5, (0,))
f.box("glass", X(478), X(534), .9, 2.1, -.5, -.49, (4,))
f.box("stone", X(452), X(560), -.05, .05, -.5, .06)
h.door(side, B, "sash", 0, -.15)
f.relief(R, side.buffer(.16, quad_segs=2).difference(side).intersection(s.box(0, Y(700), W, 99)), 0, .02)
f.box("iron", split - .04, split + .04, 0, H, 0, .07)
h.parapet(B, H)
h.chimneys(B, H)
h.save()
