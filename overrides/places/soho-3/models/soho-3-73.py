from block import *

C, D, T = "stone", "sash:dark", "stone:shade"
h = Block("73", BASE | {C: (0xd4ceba, 0, .85), T: (0xbab29e, 0, .85), D: (0x172023, 0, .6), "green": (0x3c5c30, 0, .9),
                        "red": (0xa03038, 0, .8), "lamp": (0xffb850, 0, .4), "wood": (0x6a4026, 0, .7), "in": (0x8a5430, 0, .8)},
          [(163, 418, 775, 106)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 3.5
h.body(C, head, floor="wood")
f1 = h.wins([(225, 269), (305, 351)], 456, 540)
f2 = h.wins([(225, 264), (305, 351)], 335, 398)
h.face(C, head, H, f1 + f2)
for q in f1:
    h.win(q, C, 2, 2, -.2, None, D)
    x0, y0, x1, y1 = q.bounds
    f.box(D, x0 - .18, x1 + .18, y1 + .05, y1 + .2, 0, .14)
for q in f2:
    h.win(q, C, 2, 2, -.18, C)
    x0, y0, x1, y1 = q.bounds
    f.box(T, x0, x1, y1 + .02, y1 + .22, 0, .03, (4,))
    f.box(T, x0 - .06, x1 + .06, Y(445), Y(414), 0, .03, (4,))
    for k in range(3):
        f.bump(C, x0 + (k + .5) * (x1 - x0) / 3, Y(430), .13, .03, .05, 5)
# Channelled stonework
y = 5.0
while y < Y(260):
    f.relief(T, s.box(0, y, W, y + .05).difference(s.union_all([q.buffer(.12) for q in f1 + f2])), .004, .004, "none")
    y += .42
# The great cornice, flaring out under a black crown.
f.box(T, 0, W, Y(285), Y(265), 0, .08)
f.sweep(C, [(0, Y(252)), (.15, Y(245)), (.75, Y(180)), (.8, Y(170))], -.1, W + .1)
f.row(T, 0, W, .36, .12, Y(250), Y(232), 0, .22)
f.box(D, -.15, W + .15, Y(170), Y(148), -.3, .85)
f.box(D, 0, W, Y(148), Y(106), -.6, .35)
f.beam("iron", (X(284), Y(425)), (X(240), Y(255)), .08, .08, .5)
# Flower baskets and the long planter with the name above it.
def plant(px, py, r, d=.1):
    f.bump("green", X(px), Y(py), r, d - .05, r * .6, 6)
    f.bump("red", X(px) + .1, Y(py) - .08, r * .35, d + r * .45, .08, 3)
for px, py in ((180, 500), (197, 515), (392, 478), (385, 500), (158 + 30, 628), (400, 625)):
    plant(px, py, .33)
f.box(D, 0, W, Y(605), Y(590), 0, .14)
for k in range(5):
    plant(190 + k * 49, 578, .42)
f.box(D, X(218), X(362), Y(563), Y(537), .12, .2)
h.sign("THE", X(262), X(310), Y(537), Y(537) + .26, .2, "sash", .17)
h.sign("QUEEN'S HEAD", X(220), X(360), Y(561), Y(561) + .36, .22, "sash", .17)
f.box("sash", X(166), X(208), Y(468), Y(448), 0, .03)
# The pub front under its wide arch.
arch = s.Polygon([(X(190), .04), (X(388), .04), (X(388), Y(660)), (X(355), Y(628)), (X(290), Y(617)), (X(225), Y(628)), (X(190), Y(660))])
h.face(C, DEEP, head, [arch])
f.reveal(D, arch, -.25, 0)
door = s.box(X(193), .04, X(232), 2.35)
pane = arch.intersection(s.box(X(240), .8, X(384), 9))
top = arch.intersection(s.box(X(193), 2.35, X(232), 9))
f.relief(D, arch.difference(s.union_all([door, pane, top])), -.25, -.25, "none")
f.relief("clear", pane.union(top), -.25, -.25, "none")
h.door(door, D, D, 0, -.35, True, D)
for px in (262, 300, 338):
    f.box(D, X(px), X(px) + .07, .8, Y(625), -.25, -.2, (4,))
f.box(D, X(240), X(384), 2.25, 2.35, -.25, -.19)
f.box(D, X(238), X(388), 0, .8, -.25, -.18)
for a in (163, 392):
    for k in range(3):
        f.box(C, X(a), X(a + 25), .1 + k * .92, .9 + k * .92, 0, .07, (3, 4))
h.counter(X(260), X(375), "wood", D, -1.9)
h.goods(X(250), X(385), (1.7,), ("wood", "lamp", "sash"), 4)
h.cafe(X(330), -1.0)
h.lights(.6, W - .6, 2.5, -.9, 4)
h.chimneys(C, H)
h.save()
