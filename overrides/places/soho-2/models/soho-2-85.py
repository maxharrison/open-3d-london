import copy

from block import *


def step(h, d):
    """Draw on a plane that stands d metres in front of the wall."""
    g = copy.copy(h.f)
    g.a, g.b = g.a + g.out * d, g.b + g.out * d
    h.f = g
    return g


def flat(f, name, x0, x1, h0, h1, d=.012):
    f.relief(name, s.box(x0, h0, x1, h1), d, d, "none")


def win(self, w, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
    """A light window: a pane on a plate of the colour of the frame, with its bars on top."""
    f = self.f
    x0, h0, x1, h1 = w.bounds
    f.reveal(wall, w, d, 0)
    if glass == "clear":
        f.relief(wood, w.difference(w.buffer(-.06, join_style="mitre")), d, d + .03, "none")
        f.relief(glass, w, d, d, "none")
    else:
        flat(f, wood, x0, x1, h0, h1, d)
        flat(f, glass, x0 + .06, x1 - .06, h0 + .06, h1 - .06, d + .012)
    for k in range(1, cols):
        c = x0 + (x1 - x0) * k / cols
        flat(f, wood, c - .018, c + .018, h0 + .05, h1 - .05, d + .025)
    for k in range(1, rows):
        c = h0 + (h1 - h0) * k / rows
        flat(f, wood, x0 + .05, x1 - .05, c - .018, c + .018, d + .025)
    if sill:
        f.box(sill, x0 - .07, x1 + .07, h0 - .1, h0, -.02, .09, (0, 3, 4, 5))


Block.win = win


B, C, K = "brick", "stucco", "slate"
h = Block("85", BASE | {B: (0x84452f, 0, .9), C: (0xbdb9ae, 0, .85), "sash": (0xb9b6aa, 0, .6), "iron": (0x202a29, .2, .5), 
                        "panel": (0x5b7fa8, 0, .6), "red": (0xa8322c, 0, .5), "green": (0x4b5f3c, 0, .9), "in": (0x7d4a44, 0, .9), "wood": (0x6e4630, 0, .7)},
          [(278, 1250, 1190, 375)], 17.8)
H = h.H
h.keep = ("red", "panel", "green")
h.j["roofs"] = [{"from_front": 0, "to": 1.8, "height": H}, {"from_front": 1.8, "to": 7, "height": 21.2}, {"from_front": 7, "to": 13, "height": 22.1},
                {"from_front": 13, "to": 15, "height": 18.3}, {"from_front": 15, "to": 60, "height": 15.8}]
f, X, Y, W = h.f, h.X, h.Y, h.W
head = Y(1046)
h.body(B, head, floor="wood")
cols = [(470, 562), (585, 683), (708, 808), (834, 941), (967, 1077)]
r1, r2 = h.wins(cols, 418, 480), h.wins(cols, 548, 612)
log = h.wins([(300, 433), (1107, 1228)], 422, 622)
rest = [h.rect(1172, 1228, 648, 718), h.rect(1172, 1228, 786, 858), h.rect(1136, 1238, 918, 984)]
# The glazed part behind its steel frame, and the glass storey below the panel.
left = s.box(X(290), head, X(562), Y(703))
over = s.box(X(562), head, X(1122), Y(900))
h.face(B, head, H, r1 + r2 + log + rest + [left, over])
for w in r1 + r2 + rest:
    f.relief("sash", w.buffer(.1, join_style="mitre").difference(w), .04, .04, "none")
    x0, y0, x1, y1 = w.bounds
    f.reveal("sash", w, -.14)
    f.relief("glass", w, -.14, -.14, "none")
    a = x0 + .72 * (x1 - x0)
    flat(f, "iron", a - .03, a + .03, y0, y1, -.12)
    flat(f, "iron", x0, a, y0 + .68 * (y1 - y0), y0 + .68 * (y1 - y0) + .06, -.12)
for w, back in zip(log, ("iron", C)):
    f.relief("sash", w.buffer(.12, join_style="mitre").difference(w), 0, .06)
    f.reveal(C, w, -.4)
    f.relief(back, w, -.4, -.4, "none")
    x0, y0, x1, y1 = w.bounds
    if back == C:
        f.relief(K, s.Polygon([(x0, y1), (x1, y1), (x0, y0 + 1.6)]), -.39, -.39, "none")
    else:
        f.railing("iron", x0, x1, y0, y0 + 1.0, -.2, .2)
f.reveal(B, left, -.3)
lw = [h.rect(a, b, y0, y1) for y0, y1 in ((712, 782), (832, 905), (944, 1003)) for a, b in ((322, 450), (466, 517))]
f.relief(C, left.difference(s.union_all(lw)), -.25, -.25, "none")
for w in lw:
    x0, y0, x1, y1 = w.bounds
    f.relief("glass", w, -.29, -.29, "none")
    f.relief("sash", w.difference(w.buffer(-.06, join_style="mitre")), -.24, -.24, "none")
    for k in range(1, 4 if x1 - x0 > 2 else 2):
        c = x0 + k * (x1 - x0) / (4 if x1 - x0 > 2 else 2)
        flat(f, "sash", c - .03, c + .03, y0, y1, -.24)
for y in (795, 912):
    f.box(K, X(284), X(562), Y(y) - .12, Y(y) + .08, -.25, .2)
for k in range(6):
    c = X(284) + k * (X(562) - X(284)) / 5
    f.box("iron", c - .035, c + .035, head, Y(740), .16, .24, (0, 1, 4))
for y in (740, 772, 810, 852, 880, 938, 980):
    f.box("iron", X(282), X(562), Y(y) - .025, Y(y) + .025, .18, .22, (4,))
f.reveal(K, over, -.3)
f.relief("glass", over, -.3, -.3, "none")
for c in (700, 826, 957):
    f.box(C, X(c) - .14, X(c) + .14, head, Y(900), -.3, .02, (0, 1, 4))
for k in range(1, 9):
    c = X(562) + k * (X(1122) - X(562)) / 9
    f.box("iron", c - .03, c + .03, head, Y(900), -.3, -.24, (0, 1, 4))
f.box("iron", X(562), X(1122), Y(976) - .03, Y(976) + .03, .12, .17, (4,))
# The advert is a plain panel.
f.box("panel", X(565), X(1170), Y(893), Y(640), 0, .75)
f.box("iron", X(562), X(1173), Y(900), Y(893), 0, .78)
for c in (682, 856, 1046):
    f.box("iron", X(c) - .15, X(c) + .15, Y(893), Y(893) + .15, .95, 1.2)
    f.box("iron", X(c) - .03, X(c) + .03, Y(898), Y(893), .6, 1.1)
# Ground floor.
bays = [(292, 445), (465, 570), (585, 690), (706, 820), (836, 950), (972, 1085)]
ops = [s.box(X(a), .06, X(b), Y(1060)) for a, b in bays]
end = s.box(X(1132), .06, X(1235), Y(1052))
h.face(C, DEEP, head, ops + [end], 0, 0, X(1122))
h.face(B, DEEP, head, [end], 0, X(1122), W)
for i, w in enumerate(ops):
    x0, y0, x1, y1 = w.bounds
    f.reveal(K, w, -.3)
    f.relief("clear", w, -.3, -.3, "none")
    n = 4 if i == 2 else 2
    for k in range(n + 1):
        c = x0 + .035 + k * (x1 - x0 - .07) / n
        f.box("iron", c - .035, c + .035, y0, y1, -.3, -.22, (0, 1, 4))
    f.box("iron", x0, x1, y0, y0 + .15, -.3, -.22, (4,))
    if i == 2:
        f.box("red", x0, x1, y1 - .42, y1 - .02, -.3, -.1)
        f.box("iron", x0, x1, 2.05, 2.13, -.3, -.22, (4,))
    h.lights(x0, x1, 2.6, -1.0, 2, "sash")
f.reveal(B, end, -.2)
f.relief(K, end, -.2, -.2, "none")
c = (end.bounds[0] + end.bounds[2]) / 2
f.box("sash", c - .03, c + .03, .06, end.bounds[3], -.2, -.17, (0, 1, 4))
f.box("sash", end.bounds[0] - .1, end.bounds[2] + .1, end.bounds[3], end.bounds[3] + .15, 0, .06, (4,))
f.box("iron", X(690), X(1122), head - .1, head + .12, 0, .2)
# The glass canopy.
a, b = .02, X(690)
h.m.hexa("clear", [f.at(a, head - .05, .02), f.at(a, head + .12, 1.3), f.at(b, head + .12, 1.3), f.at(b, head - .05, .02),
                   f.at(a, head, .02), f.at(a, head + .17, 1.3), f.at(b, head + .17, 1.3), f.at(b, head, .02)])
for k in range(6):
    c = a + .05 + k * (b - a - .1) / 5
    h.m.beam("iron", f.at(c, head - .1, 0), f.at(c, head + .08, 1.3), .07, .09, f.normal)
f.box("iron", a, b, head + .08, head + .2, 1.28, 1.34)
# Inside: the bar, tables and plain boards.
h.counter(X(710), X(945), "sash", "wood", -2.1)
h.goods(X(710), X(945), (1.5, 2.0), ("red", "sash", "green", "wood"), 9)
for c in (330, 400, 1030):
    h.cafe(X(c), -1.1)
# The roof terrace.
f.box("sash", 0, W, H, H + .1, -.55, .06)
f.box("green", X(480), X(1180), H + .05, H + .75, -.95, -.5, (0,))
for k in range(7):
    f.bump("green", X(510) + k * (X(1160) - X(510)) / 6, H + .7 + .12 * (k % 3), .55, -.6, .3, 5)
f.railing("iron", .1, X(470), H + .1, H + 1.1, -.3, .5)
f.relief("glass", s.box(X(480), H + .8, X(1180), 20.8), -1.64, -1.64, "none")
for k in range(7):
    c = X(480) + k * (X(1180) - X(480)) / 6
    f.box(C, c - .15, c + .15, H, 21.2, -1.7, -1.5, (0, 4))
for a, d in ((0, 4.6), (W - .6, 5.5)):
    f.box(B, a, a + .6, 21, 23.1, -d - 1, -d, (0,))
h.save()
