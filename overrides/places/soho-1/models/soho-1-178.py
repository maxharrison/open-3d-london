from rich_r2 import *

B, C, IN, N = "brick", "stone", "stucco:in", "navy"
h = Rich("178", {B: (0x7d4838, 0, .9), C: (0xcbc3b0, 0, .85), IN: (0xd8a868, 0, .8), N: (0x23283a, 0, .6), "granite": (0x6e5547, 0, .6),
                 "wood": (0x6a4426, 0, .7), "gold": (0xd2ad62, 0, .5)}, [(187, 612, 797, 97)], 13.8,
         [((529757.62, 180894.71), (529756.13, 180894.77))])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
x = lambda *q: tuple(X(p) for p in q)
head = Y(598)
h.body(B, head, inner=IN, floor="wood", cap=0)
h.back(head, IN)


def lines(W, ends=True):
    f = h.f
    f.cornice(C, 0, W, Y(145), H, .42, ends=True)
    h.bar(C, 0, W, Y(160), Y(145), .06)
    f.cornice(C, 0, W, Y(268), Y(233), .42, ends=True)
    h.bar(C, 0, W, Y(282), Y(268), .08)
    f.cornice(C, 0, W, head - .12, Y(588), .15, ends=True)


def rows(c3, c2, doors, c1):
    return ([s.box(a, Y(241), b, Y(177)) for a, b in c3], [seg(a, b, Y(430 if (a, b) in doors else 406), Y(322), .12) for a, b in c2],
            [seg(a, b, Y(560), Y(472), .12) for a, b in c1])


def upper(groups, s0, s1):
    top, mid, low = groups
    h.face(B, head, H, top + mid + low)
    h.ws(top, B, 2, 2, sill=None)
    h.ws(mid, B, 1, 3)
    h.ws(low, B, 1, 2)


c2 = [x(253, 297), x(320, 363), x(441, 486), x(510, 555)]
upper(rows([x(257, 297), x(315, 355), x(448, 489), x(508, 551)], c2, c2[:2], [x(258, 300), x(321, 363), x(441, 487), x(509, 556)]), 0, W)
lines(W)
# Brick hoods over the arched windows, the small columns and the panels under the sills.
for a, b in c2:
    f.relief(B, seg(a - .25, b + .25, Y(312), Y(298), .14).difference(s.box(0, 0, 0, 0)), 0, .05)
for a, b in c2[2:]:
    f.box(C, a - .1, b + .1, Y(433), Y(408), 0, .08, (4,))
for p in (241, 306, 373, 428, 498, 570):
    c = X(p)
    h.post(C, c - .15, c + .15, Y(562), Y(440), .12, C)
    f.box(C, c - .19, c + .19, Y(592), Y(560), 0, .14, (4,))
for a, b in ((232, 382), (419, 579)):
    f.box(C, *x(a, b), Y(588), Y(564), 0, .07, (4,))
f.cornice(C, *x(412, 584), Y(447), Y(433), .22)
# The balcony, which goes round the corner.
f.box(C, 0, X(385), Y(447), Y(434), 0, .8, (4,))
h.rail(0, X(385), Y(434), Y(384), .78, .22)
for p in (241, 306, 373):
    f.box(C, X(p) - .12, X(p) + .12, Y(462), Y(446), .1, .55, (1, 4))
f.beam("iron", (X(385) - .02, Y(386)), (X(385) - .02, Y(386) + .05), .04, .04, .4)
# The pediment and the tall pilaster at the right end.
f.gable(C, *x(215, 383), H - .05, Y(58) - H, -.8, .42)
f.relief(B, s.Polygon([(X(255), H + .08), (X(343), H + .08), (X(299), Y(76))]), .43, .43, "none")
for lo, hi in ((575, 282), (233, 146)):
    h.post(C, *x(586, 611), Y(lo), Y(hi), .14, C)
f.gable(C, *x(370, 428), Y(598), .45, 0, .27)
# The cut corner.
h.use(1)
V = h.W
m = (V / 2 - .4, V / 2 + .4)
upper(rows([m], [m], [m], [m]), 0, V)
lines(V)
g = h.f
g.box(C, 0, V, Y(447), Y(434), 0, .8, (4,))
h.rail(-.2, V + .25, Y(434), Y(384), .78, .22)
for c in (.2, V - .2):
    h.post(C, c - .14, c + .14, Y(592), Y(440), .12, C)
h.ends("granite", head)
h.zone(0, V, "granite", head, doors=[(.3, V - .3, "iron", True, .4)], wt=Y(660))
# Ground floor: one restaurant behind two boards and two awnings.
h.use(0)
h.ends("granite", head)
M = X(400)
for z0, z1, a, b, door in ((0, M, 234, 381, (343, 378)), (M, W, 419, 584, (545, 581))):
    h.zone(z0, z1, "granite", head, [x(a, door[0] - 4)], [(*x(*door), "iron", True, .3)], wt=Y(672), stall=.5, board=(Y(665), Y(614), N), bx=x(a - 1, b + 1),
           word="OLLE", ink="gold", lh=.42, riser=N)
for a, b in ((192, 231), (384, 417), (586, 610)):
    h.post("granite", *x(a, b), 0, Y(655), .1)
    f.box(C, *x(a - 2, b + 1), Y(656), Y(630), 0, .15, (4,))
    f.box(C, *x(a, b), Y(630), head, 0, .08, (4,))
for a, b in ((206, 383), (418, 586)):
    h.awning(N, *x(a, b), Y(668), Y(695), 1.0, .2)
for c in (2.2, 6.6):
    h.cafe(c, -.9)
    h.lights(c - 1, c + 1.3, 2.35, -.8, 3, "gold")
h.goods(1.0, 8.4, (1.6, 2.1), ("gold", "stone", "wood"), 10)
h.stacks(H)
h.save()
