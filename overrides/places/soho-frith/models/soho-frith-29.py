from common_low1 import *

C, B, IN = "stucco", "brick", "stucco:in"
h = House("29", BASE | {C: (0xece9e0, 0, .85), B: (0x7f4d3d, 0, .9), IN: (0xe8dcc2, 0, .8), "wood": (0x7a5434, 0, .7),
                        "green": (0x1f6b48, 0, .6), "red": (0xa8302a, 0, .6)}, (138, 420, 950, 190, 14.4))
f, X, Y, W = h.f, h.X, h.Y, h.W
H = Y(190)
head = Y(722)
h.shell(B, head, H, inner=IN, floor="wood")
# Roof storey behind the gable.
h.prism("slate", h.slab(1.0, 9.5), H - .35, h.j["fronts"][0]["height"])
# First floor: stucco with the wide arched window.
arch = s.Polygon([(X(193), Y(718)), (X(360), Y(718)), (X(360), Y(626)), (X(335), Y(616)), (X(305), Y(611)), (X(250), Y(611)), (X(218), Y(616)), (X(193), Y(626))])
h.face(C, head, Y(568), [arch])
h.win(arch, C, 6, 3, -.15, C, "sash", False)
for a, b in ((X(243), X(250)), (X(303), X(310))):
    f.box("sash", a, b, Y(718), Y(612), -.15, -.07)
f.box("sash", X(193), X(360), Y(654), Y(646), -.15, -.06)
f.relief(C, arch.buffer(.1, join_style="mitre", mitre_limit=1.5).difference(arch).intersection(s.box(0, Y(718), W, 99)), 0, .05)
for y in (655,):
    for a, b in ((138, 184), (368, 420)):
        f.box(C, X(a), X(b), Y(y), Y(y) + .3, 0, .03, (4,))
f.cornice(C, 0, W, Y(575), Y(563), .14, ends=False)
plaque = s.Point(X(400), Y(669)).buffer(.24, quad_segs=3)
f.relief("iron:blue" if False else "glass", plaque, .03, .05, "none")
# Upper floors in red brick.
trip = [h.rect(a, b, 450, 538) for a, b in ((202, 241), (255, 295), (309, 350))]
top = [h.rect(a, b, 282, 375) for a, b in ((198, 239), (252, 295), (307, 350))]
h.face(B, Y(568), H, trip + top)
for w in trip + top:
    h.win(w, B, 1, 2, sill=None)
f.box(C, X(194), X(358), Y(450), Y(438), 0, .06)
f.cornice(C, X(182), X(370), Y(436), Y(416), .2, ends=False)
for a, b in ((184, 198), (242, 254), (296, 308), (352, 366)):
    f.box(C, X(a), X(b), Y(538), Y(450), -.14, .04)
for a in (184, 354):
    f.box(C, X(a), X(a + 11), Y(475), Y(438), .04, .14)
f.box(C, X(196), X(358), Y(563), Y(541), 0, .06)
f.box(C, X(194), X(356), Y(383), Y(375), -.05, .1)
for a, b in ((138, 172), (378, 420)):
    f.box(C, X(a), X(b), Y(315), Y(262), 0, .05)
# The great cornice.
f.box(C, 0, W, Y(262), Y(235), 0, .06)
f.row(C, 0, W, .95, .3, Y(235), Y(220), 0, .2)
f.cornice(C, 0, W, Y(220), Y(192), .38, ends=False)
for a, b in ((140, 172), (385, 418)):
    f.box(C, X(a), X(b), Y(262), Y(220), .06, .18)
# The gable with its window and curved pediment.
gw = [h.rect(a, b, 128, 192) for a, b in ((227, 248), (253, 290), (295, 315))]
gable = h.rect(198, 345, 108, 192)
f.relief(C, gable.difference(s.union_all(gw)), -.45, -.05)
f.box(C, X(198), X(345), Y(192), H + .02, -1.0, -.45)
for w in gw:
    f.window(w, -.2, 1, 2, .03, .05)
for sgn, a in ((-1, 198), (1, 345)):
    f.relief(C, s.Polygon([(X(a), Y(192)), (X(a + sgn * 24), Y(192)), (X(a + sgn * 8), Y(172)), (X(a), Y(140))]), -.3, -.08)
f.gable(C, X(196), X(347), Y(108), Y(68) - Y(108), -.9, .03, True)
f.box(C, X(194), X(349), Y(112), Y(104), -.9, .1)
for a, b in ((138, 150), (408, 420)):
    f.box(B, X(a), X(b), H, H + 1.3, -.9, -.4)
    f.box("stone", X(a), X(b), H + 1.3, H + 1.4, -.93, -.37)
# Board, blade sign and awning.
bh = Y(780)
f.box(C, 0, W, bh, head, -.25, .08)
f.box(C, 0, W, head - .04, head + .06, -.05, .13)
h.sign("BAR ITALIA", X(205), X(355), Y(762), Y(737), .082, "green", .17)
f.box("iron", X(146), X(160), Y(705), Y(618), 0, .12)
f.box("red", X(144), X(162), Y(698), Y(625), .03, .11)
for a in (662,):
    f.box("sash", X(147), X(159), Y(a + 8), Y(a), .11, .12)
# The shop: flats door on the left, open glazed front and shop door.
flat = s.box(X(146), .05, X(167), 2.6)
w1 = s.box(X(175), .6, X(232), 2.6)
door = s.box(X(236), .05, X(290), 2.6)
w2 = s.box(X(294), .6, X(385), 2.6)
h.face(C, DEEP, bh, [flat, w1, door, w2])
h.door(flat, C, "wood", .35)
h.door(door, C, "iron", .4, -.25, True)
h.win(w1, C, 2, 1, -.14, None, "iron", False, "clear")
h.win(w2, C, 2, 1, -.14, None, "iron", False, "clear")
for a, b in ((168, 174), (387, 418)):
    f.box(C, X(a), X(b), 0, bh, 0, .05)
f.box("stone", X(396), X(416), Y(803), Y(789), .05, .07)
h.awning("green", X(166), X(390), Y(783), Y(801), .8)
# Inside: the coffee counter, bottles and stools.
h.goods(1.3, 5.4, (1.8,), ("green", "red", "sash", "wood"), 4)
f.box("wood", 2.8, 5.3, .04, 1.05, -1.9, -1.4, (0,))
f.box("stone", 2.75, 5.35, 1.05, 1.11, -1.95, -1.35)
f.box("iron", 3.8, 4.4, 1.11, 1.55, -1.8, -1.5)
for x in (1.5, 4.5):
    f.box("iron", x - .03, x + .03, 0, .66, -.93, -.87, (0, 1))
    f.box("red", x - .16, x + .16, .66, .73, -1.06, -.74, (0,))
h.save()
