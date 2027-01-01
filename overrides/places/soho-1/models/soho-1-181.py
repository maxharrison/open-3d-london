from rich_r2 import *

B, C, IN = "brick", "stone", "stucco:in"
Rich.slim = True
h = Rich("181", {B: (0x7f4c3b, 0, .9), C: (0xa89a80, 0, .85), IN: (0xdccfae, 0, .8), "granite": (0x85705f, 0, .6), "red": (0xa81f38, 0, .5),
                 "stucco:board": (0x43474b, 0, .7), "wood": (0x6a4426, 0, .7), "gold": (0xd9a93a, 0, .6), "plum": (0x7c2340, 0, .6)},
         [(245, 985, 985, 290)], 14.7, alias={"plum": "red", "stucco:in": "sash"})
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
G = "stucco:board"
head = Y(780)
h.body(B, head, inner=IN, floor="wood", cap=0)
h.back(head, IN)
h.mansard(16.1, 1.0)
h.prism("slate", h.plan.difference(h.strips(4.2)), 14.4, 17.7)
x = lambda *q: tuple(X(p) for p in q)
ROWS = [(Y(746), Y(653)), (Y(580), Y(495)), (Y(415), Y(337))]
h.twin([(*x(335, 475), [x(352, 374), x(387, 426), x(438, 460)]), (*x(725, 912), [x(741, 780), x(794, 834), x(848, 888)])],
       (*x(565, 647), x(580, 630)), [x(540, 565), x(652, 676)], ROWS,
       [(Y(762), C), (Y(627), C), (Y(468), C), (Y(588), B), (Y(425), B)], head, [W - .12])
h.dorm(*x(372, 443), H - .1, 16.8, C, 2, d1=.0, head="hip", rise=.95, over=.35)
h.dorm(*x(580, 645), H - .1, 16.9, C, 1, d1=.0, head="gable", rise=1.5, over=.12)
h.dorm(*x(775, 895), H - .1, 16.8, C, 2, d1=.0, head="hip", rise=.95, over=.35)
# Ground floor.
h.ends("granite", head)
h.zone(0, X(530), "granite", head, [x(352, 525)], [(*x(290, 346), "iron", True, 0)], wt=Y(868), stall=.3, board=(Y(864), Y(800), "plum"), word="NUSADUA", ink="gold", lh=.55,
       wx=x(360, 510), riser="plum", cols=3)
f.box("gold", *x(250, 305), Y(858), Y(806), .1, .115, (4,))
f.box("plum", *x(352, 525), .95, 1.2, -.15, -.12, (4,))
h.granite_door(*x(530, 665), head, *x(568, 631), "EGMONT HOUSE", Y(815))
h.zone(X(665), W, "granite", head, [x(672, 880)], [(*x(886, 935), G, True, .45)], wt=Y(856), stall=.75, board=(Y(852), Y(812), G), bx=x(667, 940), cols=3, riser=G)
h.sign("ZHANGLIANG", *x(700, 815), Y(842), Y(822), .105, "sash", .18)
h.sign("MALATANG", *x(828, 932), Y(842), Y(822), .105, "sash", .18)
h.post("granite", *x(943, 980), 0, Y(805), .1, C)
h.post("granite", *x(247, 272), 0, Y(868), .06)
h.bar(C, 0, W, head - .1, head + .12, .15)
for q in (3.4, 9.6, 12.2):
    h.cafe(q, -.9)
h.goods(9.2, 13.0, (1.6, 2.1), ("red", "gold", "stone"), 7)
h.lights(9.2, 13.0, 2.4, -1.0, 3, "gold")
h.stacks(17.6)
h.save()
