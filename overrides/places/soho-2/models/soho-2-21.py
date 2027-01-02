from util_h1 import *

B, R, RED, BL, SH = "brick", "brick:red", "sash:red", "sash:blue", "iron:shut"
h = Block("21", BASE | {B: (0x62493a, 0, .9), R: (0x8a4636, 0, .9), RED: (0xbc2420, 0, .6), BL: (0x2468b0, 0, .5), SH: (0x2a2b2e, .3, .6),
                        "sash:green": (0x2f8c54, 0, .6)}, [(135, 615, 800, 75)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(608)
h.body(B, head)
xs = [(188, 245), (281, 344), (448, 511)]
ups = [h.wins(xs, 145, 213), h.wins(xs, 297, 375), h.wins(xs, 455, 545)]
small = [h.rect(544, 575, 112, 167), h.rect(544, 575, 250, 290), h.rect(546, 578, 375, 450)]
flat = [w for r in ups for w in r] + small
h.face(B, head, H, flat)
for w in flat:
    h.win(w, B, 1, 2, -.18, "stone")
for w in ups[1] + ups[2] + small[1:]:
    x0, _, x1, y1 = w.bounds
    f.box(R, x0 - .06, x1 + .06, y1, y1 + .25, 0, .025, (4,))
h.parapet(B, H, B)
w = ups[0][2]
for k in range(5):
    f.bump("sash:red", w.bounds[0] + .12 + k * .15, w.bounds[1] + .22 + (k % 2) * .14, .14, -.08, .05, 4)
f.box("sash", X(138), X(175), Y(540), Y(505), 0, .03)
f.box("iron", X(588), X(594), head, H - .1, 0, .1)
# Boards.
b0, b1 = Y(604), Y(554)
f.box(RED, 0, X(290), b0, b1, 0, .09)
f.box("sash", X(290), X(548), b0, b1, 0, .09)
f.box(BL, X(548), W, b0, b1, 0, .09)
h.sign("BASEMENT", X(145), X(280), Y(592), Y(566), .11, "sash", .18)
h.sign("BSMNT", X(298), X(385), Y(594), Y(564), .11, "sash:green", .2)
h.sign("MAGAZINE", X(388), X(540), Y(594), Y(564), .11, BL, .2)
# Closed shop and the door to the flats.
left = s.box(X(142), .05, X(318), Y(655))
right = s.box(X(342), .05, X(535), Y(655))
door = s.box(X(550), .05, X(602), Y(652))
h.face(B, DEEP, head, [left, right, door])
shutter(h, left, RED, SH, .3)
shutter(h, right, SH, "iron", .2)
for k in (1, 2, 3, 4):
    x = left.bounds[0] + k * (left.bounds[2] - left.bounds[0]) / 5
    f.box(SH, x - .02, x + .02, .05, left.bounds[3], -.12, -.09, (0, 1, 4))
h.door(door, B, "iron", .5, -.18, False)
for a, b in ((140, 327), (330, 552)):
    h.awning(RED, X(a), X(b), Y(612), Y(652), .5, .2)
h.save()
