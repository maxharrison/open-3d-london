from mine_h8 import *

B, C, Pk, Na, F = "brick", "stone", "stucco:pink", "stucco:navy", "sash:frame"
h = Block("170", BASE | WARM | {B: (0x874436, 0, .9), Pk: (0xa8356c, 0, .7), Na: (0x232358, 0, .6), F: (0x3a3c3a, 0, .5), "wood": (0x2e231e, 0, .7)},
          [(150, 688, 920, 230)], 16.6)
H, f, X, Y, W = h.H, h.f, h.X, h.Y, h.W
head = Y(722)
h.body(B, head, floor="wood")
five = ((177, 245), (288, 352), (373, 438), (460, 525), (578, 646))
wins = [R(h, a, b, y0, y1) for y0, y1 in ((602, 702), (458, 540)) for a, b in five] + \
       [R(h, a, b, 322, 392) for a, b in ((291, 357), (379, 445), (466, 531))]
rounds = [s.Point(X(a), Y(b)).buffer(.6, quad_segs=3) for a, b in ((212, 367), (617, 355))]
h.face(B, head, H, wins + rounds)
for w in wins:
    h.win(w, B, 2, 1, -.18, None, F)
    x0, y0, x1, y1 = w.bounds
    f.box(F, x0, x1, y1 - .5, y1 - .44, -.18, -.15, (4,))
for w in rounds:
    f.reveal(B, w, -.2, 0)
    f.relief("glass", w, -.2, -.2, "none")
    f.relief(F, w.difference(w.buffer(-.08)), -.2, -.17, "none")
for y0, y1, o in ((718, 704, .1), (592, 576, .1), (445, 425, .06), (420, 408, .14), (312, 292, .1)):
    f.box(C, 0, W, Y(y0), Y(y1), 0, o)
for a, b in ((177, 250), (270, 552), (575, 662)):
    f.box(C, X(a), X(b), Y(550), Y(540), 0, .09)
f.box(C, X(272), X(550), Y(402), Y(392), 0, .09)
# Gable over the middle.
f.box(C, X(368), X(470), Y(310), H, 0, .12)
f.box(B, X(368), X(470), H, Y(232), -.3, .02)
f.box(C, X(368), X(470), H, Y(250), .02, .1)
f.gable(C, X(362), X(476), Y(250), .65, -.3, .14, True)
for a in (212, 625):
    f.box(C, X(a - 9), X(a + 9), Y(325), Y(292), .1, .14)
for a, b in ((150, 182), (652, 688)):
    f.box(B, X(a), X(b), H, Y(215), -.4, 0)
    f.gable(C, X(a), X(b), Y(215), .55, -.4, .03)
# Ground floor.
left = R(h, 168, 258, 775, 915)
shop = R(h, 272, 540, 775, 892)
door = R(h, 576, 643, 775, 918)
h.face("wood", DEEP, Y(760), [left], .02, 0, X(268))
h.face(B, Y(760), head, [], .02) if False else f.box(B, 0, X(268), Y(760), head, 0, .03)
f.box(Na, X(268), X(547), 0, head, -.3, .03, (4,)) if False else None
f.relief(Na, s.box(X(268), DEEP, X(547), head).difference(shop), .03, .03, "none")
f.relief(Pk, s.box(X(547), DEEP, W, head).difference(door), .04, .04, "none")
h.door(left, "wood", "wood", 0, -.15, False, "iron")
h.shopwin(shop, Na, 4, "iron")
h.door(door, Pk, "wood", .3, -.4, True, "iron")
f.box("stone", X(205), X(210), .2, Y(820), .03, .07)
h.sign("TAMARIND", X(372), X(444), Y(759), Y(746), .06, "sash", .16)
h.sign("KITCHEN", X(378), X(438), Y(773), Y(763), .06, "sash", .16)
f.box("iron", X(562), X(588), Y(765), Y(728), .04, .14)
f.box("sash", X(555), X(572), Y(870), Y(846), .04, .07)
for x in (X(320), X(420), X(500)):
    h.cafe(x, -1.0)
h.lights(X(280), X(540), 2.4, -1.0, 4)
h.parapet(B, H)
h.keep = ("stucco:pink", "stucco:navy")
h.save()
