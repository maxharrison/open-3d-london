from block import *

B, S, C, IN = "brick", "stone", "stucco", "stucco:in"
h = Block("82", BASE | {B: (0x7d6442, 0, .9), S: (0xa89472, 0, .8), C: (0xe9e7e0, 0, .85), IN: (0xd8cdb4, 0, .8),
                        "sash:blue": (0x5d93c4, 0, .6), "wood": (0x7a5a3c, 0, .7), "lamp": (0xffd890, 0, .4)}, [(172, 765, 850, 130)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(603)
h.body(B, head, inner=IN, floor="wood")
pairs = [(226, 256), (262, 290), (330, 358), (366, 396), (433, 461), (470, 498), (538, 566), (574, 603), (645, 671), (679, 708)]
arches = [f.opening(X((a + b) / 2), (X(b) - X(a)) / 2, Y(248), Y(214), True, 3) for a, b in pairs]
bays = [(229, 287), (332, 391), (434, 494), (539, 596), (646, 701)]
wins = [h.rect(a, b, y0, y1) for y0, y1 in ((500, 588), (355, 433)) for a, b in bays]
h.face(B, head, H, wins)
for a in arches:
    f.relief("glass", a, .012, .012, "none")
    x0, y0, x1, y1 = a.bounds
    f.box("sash", x0, x1, y1 - .33, y1 - .28, .012, .03, (0, 1, 3, 4, 5))
for i, (a, b) in enumerate(bays):
    p, q = pairs[2 * i], pairs[2 * i + 1]
    f.box(S, X(p[0] - 8), X(q[1] + 8), Y(212), Y(182), 0, .05, (4,))
    f.box(S, X((p[1] + q[0]) / 2 - 5), X((p[1] + q[0]) / 2 + 5), Y(215), Y(175), .05, .11)
    f.box(S, X(p[0] - 8), X(q[1] + 8), Y(182), Y(174), 0, .09, (1, 4))
for w in wins:
    h.win(w, B, 2, 1, -.18, None)
    x0, y0, x1, y1 = w.bounds
    f.box("sash", x0, x1, y1 - .45, y1 - .39, -.17, -.13, (4,))
    f.box(S, x0 - .1, x1 + .1, y1, y1 + .18, 0, .07, (1, 4))
for a, b in bays:
    f.box(S, X(a - 2), X(b + 2), Y(480), Y(448), 0, .04, (0, 1, 3, 4, 5))
for a, b in ((178, 215), (287, 322), (392, 430), (500, 536), (603, 642), (712, 757)):
    f.box(B, X(a), X(b), Y(600), Y(330), 0, .08)
    f.box(S, X(a) - .05, X(b) + .05, Y(345), Y(328), 0, .13)
    f.box(B, X(a), X(b), Y(248), Y(150), 0, .07, (1, 3, 4))
h.band(S, 325, .22, .09)
f.box(S, 0, W, Y(290), Y(268), 0, .18, (4, 3, 5))
f.box(S, 0, W, Y(268), Y(250), 0, .42, (4, 3, 5))
f.box(S, 0, W, Y(155), Y(132), 0, .18, (4, 3, 5))
h.parapet(B, H, S)
# White ground floor.
door = s.box(X(224), .05, X(285), Y(678))
glass = [s.box(X(a), Y(b0), X(a + 62), Y(b1)) for a in (330, 433, 538) for b0, b1 in ((670, 648), (740, 678), (812, 752))]
blue = s.box(X(648), Y(785), X(705), Y(678))
lights = [s.box(X(648), Y(672), X(703), Y(648))]
h.face(C, DEEP, head, [door, blue, *glass, *lights])
h.door(door, C, "iron", .45, -.25, True, "iron")
h.sign("17-18", X(234), X(276), Y(708), Y(692), -.2, "sash", .15)
for i, w in enumerate(glass):
    f.reveal(C, w, -.14, 0)
    f.relief("clear" if i % 3 == 1 else "glass", w, -.14, -.14, "none")
h.door(blue, C, "sash:blue", 0, -.2, False, "sash:blue")
for w in lights:
    h.win(w, C, 1, 1, -.14, None, "iron", False)
for a, b in ((172, 220), (290, 324), (396, 430), (500, 534), (604, 645), (718, 765)):
    f.box(C, X(a), min(X(b), W), 0, Y(636), 0, .07)
f.box(C, 0, W, Y(622), Y(600), 0, .15, (4, 3, 5))
for k in range(2):
    f.box(S, X(645), X(710), 0, Y(785) * (2 - k) / 2, .02 + .06 * k, .08 + .06 * k, (0, 4))
for a in (636, 710):
    f.box(C, X(a), X(a + 10), 0, Y(775), .02, .15)
h.goods(X(320), X(610), (1.5, 2.0), ("wood", C, "sash:blue"), 1)
h.lights(X(320), X(610), head - .25, -1.0, 0) if False else None
f.box("sash:blue", X(190), X(208), Y(712), Y(692), .07, .09)
f.box("lamp", X(630), X(636), Y(705), Y(690), .07, .12)
h.save()
