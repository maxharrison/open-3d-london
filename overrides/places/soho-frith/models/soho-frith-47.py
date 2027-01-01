from block_high2 import *

C, IN, D = "stone:wall", "stucco:in", "sash:dark"
h = Block("47", BASE | {C: (0xbab3a2, 0, .85), IN: (0xd8d2c4, 0, .8), "stucco": (0xe8e6e0, 0, .8), D: (0x151618, 0, .5),
                        "wood": (0x5a3a26, 0, .7), "red": (0x8c3030, 0, .6), "green": (0x2e4a34, 0, .6),
                        "lamp": (0xffd890, 0, .4)}, [(110, 495, 795, 5)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(616)
h.body(C, head, inner=IN, floor="slate", cap=0)
top = h.wins([(214, 252), (273, 311), (332, 371)], 108, 184)
mid = h.wins([(212, 256), (273, 318), (333, 378)], 260, 350)
low = h.wins([(215, 260), (276, 320), (337, 381)], 432, 534)
slit = (h.wins([(149, 167), (429, 444)], 113, 180) + h.wins([(149, 170), (431, 448)], 258, 348)
        + h.wins([(154, 172), (436, 451)], 424, 500))
way = s.box(X(146), .03, X(480), Y(618))
h.face(C, DEEP, H, top + mid + low + slit + [way])
h.glaze(top + mid + low, C, 2, 1, sill=None)
for w in top + mid + low:
    x0, y0, x1, y1 = w.bounds
    f.box("sash", x0, x1, y1 - .45, y1 - .39, -.14, -.1)
    f.box(C, x0 - .09, x0 - .01, y0, y1, 0, .05, (4,))
    f.box(C, x1 + .01, x1 + .09, y0, y1, 0, .05, (4,))
h.glaze(slit, C, 1, 2, sill=C)
for w in slit:
    h.lintel(C, w, .14, .06, .06)
# Cornices, panels and the carved frames of the two side strips.
for a, b, py in ((196, 396, 186), (200, 392, 243), (196, 400, 352), (208, 385, 425)):
    f.box(C, X(a), X(b), Y(py) - .06, Y(py) + .06, 0, .09, (4,))
for a, b in ((214, 260), (275, 322), (338, 386)):
    p = s.box(X(a), Y(404), X(b), Y(372))
    f.relief(C, p.difference(p.buffer(-.07, join_style="mitre")), 0, .05)
for a in (200, 262, 325, 388):
    f.box(C, X(a), X(a + 7), Y(350), Y(108), 0, .04, (4,))
f.gable(C, X(255), X(330), Y(88), .14, 0, .06)
f.gable(C, X(255), X(330), Y(68), -.14, 0, .06) if False else None
for a in (119, 176, 415, 470):
    f.box(C, X(a), X(a + 14), Y(532), Y(34), 0, .07, (4,))
    for py in (80, 95):
        f.box(C, X(a) - .03, X(a + 14) + .03, Y(py), Y(py - 5), .07, .1, (4,))
for a in (158, 439):
    for py, r in ((398, .3), (88, .22)):
        disc = s.Point(X(a), Y(py)).buffer(r, quad_segs=3)
        f.relief(C, disc.difference(disc.buffer(-.09)), 0, .08)
        f.box(C, X(a) - .1, X(a) + .1, Y(py) - .14, Y(py) + .14, 0, .1, (4,))
        for q in (-.3, .3):
            f.bump(C, X(a) + q, Y(py) - .22, .09, 0, .08)
    f.box("iron", X(a) - .14, X(a) + .14, Y(380), Y(362), .06, .14)
    for py in (522, 70):
        f.box(C, X(a) - .33, X(a) + .33, Y(py), Y(py) + .16, 0, .14)
        f.box(C, X(a) - .22, X(a) + .22, Y(py) - .22, Y(py), 0, .09)
# Top cornice with dentils.
f.row(C, 0, W, .32, .16, Y(52), Y(36), 0, .1)
f.cornice(C, 0, W, Y(36), Y(14), .15, ends=False)
h.parapet(C, H)
# The balcony course over the ground floor.
f.cornice(C, X(124), X(490), Y(552), Y(538), .15)
f.box(C, X(128), X(486), Y(580), Y(552), 0, .05)
for a in (136, 188, 412, 464):
    f.box(C, X(a), X(a + 14), Y(576), Y(556), .05, .09)
# The carved frame of the wide opening.
f.box(C, X(125), X(496), Y(610), Y(590), 0, .1)
f.cornice(C, X(122), X(498), Y(590), Y(584), .15, ends=False)
for k in range(12):
    f.bump(C, X(138 + k * 30.6), Y(600), .12, .1, .05)
for a in (126, 482):
    f.box(C, X(a), X(a + 15), 0, Y(610), 0, .08, (4,))
    for k in range(6):
        f.bump(C, X(a + 7), .35 + k * .5, .12, .08, .05)
# Behind the opening: white lobby, black folding doors, and a second door on the right.
h.face("stucco", 0, Y(618), [s.box(X(147), 0, X(312), Y(625)), s.box(X(385), .05, X(427), Y(632))], -.35, X(146), X(480))
f.reveal("stucco", way, -.35, 0)
black = s.box(X(147), .03, X(312), Y(625))
f.reveal("stucco", black, -1.1, -.35)
x0, y0, x1, y1 = black.bounds
n = 4
for k in range(n):
    a, b = x0 + k * (x1 - x0) / n + .02, x0 + (k + 1) * (x1 - x0) / n - .02
    h.door(s.box(a, .05, b, y1 - .1), D, D, 0, -1.1, True, D, "stone")
f.box(D, x0, x1, y1 - .12, y1, -1.16, -1.06)
h.door(s.box(X(385), .05, X(427), Y(632)), "stucco", "green", .5, -.55, True, "green")
f.box("red", X(330), X(370), Y(700), Y(632), -.35, -.33)
f.box("stone", X(334), X(366), Y(690), Y(668), -.33, -.32)
f.lathe("lamp", X(450), -.3, [(.02, Y(628)), (.1, Y(636)), (.02, Y(644))], 7)
f.box("slate", X(146), X(480), -.05, .03, -1.2, .1)
# A bare empty unit inside.
h.goods(.6, 3.6, (1.2, 1.9), ("wood", "slate"), 5)
h.counter(1.0, 2.8, "wood", "wood", -2.3)
h.lights(.7, 3.6, 2.6, -1.6, 4)
h.save()
