from block import *

B, C, IN, D = "brick", "stone", "stucco:in", "sash:dark"
h = Block("05", BASE | {B: (0x8b5547, 0, .9), C: (0xb4ada1, 0, .85), IN: (0xd8b070, 0, .8), D: (0x201d1e, 0, .5),
                        "wood": (0x7a5a34, 0, .6), "red": (0xff3828, 0, .4), "lamp": (0xffc860, 0, .4)}, [(200, 748, 985, 260)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(850)
h.body(C, head, inner=IN, floor="wood")
top = h.wins([(265, 307), (318, 358), (382, 442), (463, 506), (518, 560)], 336, 396)
fourth = h.wins([(263, 355), (378, 442), (462, 560)], 449, 489)
third = h.wins([(258, 353), (376, 441), (463, 562)], 563, 628)
second = h.wins([(253, 348), (373, 441), (462, 566)], 690, 782)
small = h.wins([(603, 629), (648, 673)], 391, 431)
stair = h.wins([(607, 633), (653, 677)], 502, 561) + h.wins([(610, 636), (657, 682)], 621, 690) + h.wins([(613, 640), (662, 689)], 746, 831)
shop = [s.box(X(a), .25, X(b), Y(855)) for a, b in ((240, 346), (464, 573))]
door = s.box(X(372), .03, X(440), Y(866))
flat = s.box(X(615), .03, X(714), Y(852))
holes = top + fourth + third + second + small + stair + shop + [door, flat]
split = Y(496)
h.face(C, DEEP, split, holes)
h.face(B, split, H, holes)
for w in top + small:
    h.win(w, B, 2, 1, -.14, None)
    f.box(C, w.bounds[0] - .06, w.bounds[2] + .06, w.bounds[1] - .1, w.bounds[1], 0, .06, (0, 4))
for w in fourth + third + second:
    h.win(w, B if w.bounds[1] > split else C, 4, 2, -.18, None)
for w in stair:
    h.win(w, C, 2, 1, -.16, None)
# Stone bands over the windows and the ledges below them.
for a, b, y0, y1, out in ((245, 583, 414, 440, .04), (595, 682, 372, 388, .06), (255, 570, 325, 300, .05), (232, 585, 489, 506, .15),
                          (238, 578, 633, 655, .07), (228, 582, 786, 806, .14), (603, 697, 563, 580, .1), (608, 702, 692, 715, .1),
                          (612, 712, 834, 850, .06), (230, 712, 262, 290, .12), (592, 690, 292, 330, .1)):
    f.box(C, X(a), X(b), Y(max(y0, y1)), Y(min(y0, y1)), 0, out, (4,))
f.box(C, X(603), X(673), Y(366), Y(336), 0, .04, (4,))
for a, b, y in ((200, 228, 500), (583, 604, 470), (712, 742, 465)):
    f.box(C, X(a), min(X(b), W), 0, Y(y), 0, .09, (0, 4))
    for py in (520, 545):
        f.box(C, X(a) - .02, min(X(b) + .02, W), Y(py), Y(py) + .08, .09, .13, (4,))
h.parapet(B, H, C)
# The dark shop front and the door to the flats.
h.face(D, 0, head, shop + [door, flat], .03)
for w in shop:
    h.shopwin(w, D, 2, D)
h.door(door, D, "wood", .4, -.4, True, D)
h.door(flat, C, D, .7, -.3, False, D)
h.sign("35", X(622), X(645), Y(887), Y(872), -.22, "sash", .16)
f.box("iron", X(345), X(461), Y(848), Y(810), .03, .09)
f.box("red", X(347), X(459), Y(812) - .03, Y(812), .09, .11, (4,))
f.box("red", X(347), X(459), Y(846), Y(846) + .03, .09, .11, (4,))
h.sign("DEAN STREET", X(350), X(456), Y(828), Y(815), .095, "red", .16)
h.sign("EXPRESS", X(385), X(456), Y(844), Y(831), .095, "red", .16)
for k in range(5):
    h.cafe(1.4 + k * 1.75, -1.1 - .3 * (k % 2))
h.lights(.8, W - 3.5, 2.4, -.9, 5)
h.goods(1.0, 8.0, (1.6,), ("wood", "lamp", "red"), 12)
h.chimneys(B, H)
h.save()
