from rich_r2 import *

B, C, IN = "brick", "stone", "stucco:in"
Rich.slim = True
h = Rich("70", {B: (0x7f4c3b, 0, .9), C: (0xa89a80, 0, .85), IN: (0xdccfae, 0, .8), "granite": (0x85705f, 0, .6), "red": (0xa81f38, 0, .5),
                "pink": (0xcf8792, 0, .7), "wood": (0x6a4426, 0, .7), "gold": (0xb0883e, 0, .6), "plum": (0x7c2340, 0, .6)},
         [(205, 958, 1035, 300), (0, 545, 1035, 300)], 14.9, alias={"plum": "red", "stucco:in": "sash"})
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(826)
c, phi = h.corner(0, 1, .74)
h.body(B, head, inner=IN, floor="wood", cap=0)
h.back(head, IN)
h.mansard(16.3, 1.0, hips=[(.9, 0), (0, .9)])
h.prism("slate", h.plan.difference(h.strips(4.2)), 14.6, 18.0)
x = lambda *q: tuple(X(p) for p in q)
ROWS = [(Y(788), Y(694)), (Y(613), Y(528)), (Y(442), Y(366))]
h.twin([(*x(268, 447), [x(288, 328), x(342, 380), x(393, 432)]), (*x(712, 873), [x(733, 757), x(772, 814), x(831, 853)])],
       (*x(527, 613), x(546, 597)), [x(505, 527), x(622, 645)], ROWS,
       [(Y(804), C), (Y(668), C), (Y(500), C), (Y(625), B), (Y(457), B)], head, [X(218), W - .12])
h.dorm(*x(292, 418), H - .1, 17.0, C, 2, d1=.0, head="hip", rise=.95, over=.35)
h.dorm(*x(545, 612), H - .1, 17.1, C, 1, d1=.0, head="gable", rise=1.5, over=.12)
h.dorm(*x(765, 838), H - .1, 17.0, C, 2, d1=.0, head="hip", rise=.95, over=.35)
# Gerrard Place has no picture: plain brick with the lines that run round the corner.
h.use(1)
h.face(B, DEEP, H, [])
for y in (Y(804), Y(668), Y(500)):
    h.bar(C, 0, h.W, y, y + .12, .05)
h.f.cornice(C, 0, h.W, H - .75, H - .15, .34, ends=True)
# The round corner turret with its slate spire.
o = h.corner(0, 1, 0)[0]
h.disc("granite", c, phi, .82, DEEP, head - .3)
h.loft(C, c, phi, [(.5, head - .5), (.8, head), (.95, Y(790))])
h.turret(C, c, phi, .95, Y(792), 17.3, [*ROWS, (Y(290), Y(212))], (0, 1) if np.dot(h.poly(c, phi, 1)[0] - c, h.sides[0][0].out) > np.dot(h.poly(c, phi, 1)[7] - c, h.sides[0][0].out) else (-1, 0), m=.1)
for lo, hi, r in ((Y(668), Y(655), 1.02), (Y(622), Y(612), 1.02), (Y(495), Y(480), 1.02), (Y(450), Y(440), 1.02), (Y(345), Y(300), 1.12), (17.15, 17.35, 1.25)):
    h.disc(C, c, phi, r, lo, hi)
h.loft("slate", c, phi, [(1.3, 17.35), (.85, 18.2), (.14, 20.4)])
h.loft("stone", c, phi, [(.14, 20.4), (.18, 20.6), (.07, 21.4)], 4)
# Ground floor on the avenue.
h.use(0)
h.ends("granite", head)
h.zone(0, X(500), "pink", head, [x(357, 497)], [(*x(283, 345), "wood", False, 0)], wt=Y(900), stall=.3, board=(Y(893), Y(834), "pink"), frame="wood", riser="wood")
f.relief("wood", s.affinity.scale(s.Point(X(366), Y(864)).buffer(1, quad_segs=4), X(443) - X(366), .38), .1, .15)
h.post("granite", *x(207, 232), 0, Y(868), .1, C)
f.box("stone", *x(262, 281), 0, Y(900), 0, .08, (0, 4))
f.box("stone", *x(346, 355), 0, Y(900), 0, .08, (0, 4))
h.granite_door(*x(500, 640), head, *x(536, 598), "NASSAU HOUSE", Y(864))
h.zone(X(640), W, "granite", head, [x(706, 915)], [(*x(645, 700), "iron", True, 0)], wt=Y(918), stall=.35, board=(Y(916), Y(848), "plum"), cols=3, riser="plum")
f.box("gold", *x(650, 905), Y(910), Y(856), .1, .115, (4,))
f.box("plum", *x(706, 915), 1.0, 1.25, -.15, -.12, (4,))
h.bar(C, 0, W, head - .1, head + .12, .15)
h.goods(2.6, 5.5, (.9, 1.5, 2.1), ("wood", "gold", "red", "stone"), 7)
for q in (10.2, 12.6):
    h.cafe(q, -.9)
h.stacks(18.0)
h.save()
