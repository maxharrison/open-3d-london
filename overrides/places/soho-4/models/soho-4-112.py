from block import *

B, G, GD, GO = "brick", "sash:green", "sash:deep", "sash:gold"
h = Block("112", BASE | {B: (0x88493a, 0, .9), G: (0x4d6354, 0, .6), GD: (0x123a2b, 0, .45), GO: (0xcaa95a, .3, .4),
                         "green": (0x2f4a28, 0, .9), "in": (0xa87c55, 0, .9), "wood": (0x5c3a24, 0, .7),
                         "stone": (0x8a5040, 0, .85), "sash": (0xe8e5dc, 0, .6)}, [(55, 778, 595, 20)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(410)
h.body(B, head, floor="slate")
up = h.wins([(115, 170), (213, 268), (315, 370), (420, 477), (525, 583), (634, 708)], 75, 188)
low = h.wins([(114, 170), (214, 269), (309, 357), (418, 476), (524, 582), (636, 706)], 250, 362)
h.face(B, head, H, up + low)
for w in up + low:
    h.win(w, B, 1, 2, -.16, None, G)
    x0, y0, x1, y1 = w.bounds
    f.relief(G, w.buffer(.09, join_style="mitre").difference(w), 0, .045)
f.cornice("stone", X(75), W, Y(240), Y(218), .12, ends=False)
f.cornice("stone", 0, W, Y(70), Y(40), .16, ends=False)
h.parapet(B, H, "stone")
top = Y(408)
opens = [(112, 160), (192, 258), (320, 392), (431, 509), (532, 608), (631, 711)]
holes = [s.box(X(a), 0 if i == 0 else Y(543), X(b), Y(447)) for i, (a, b) in enumerate(opens)]
h.face(GD, DEEP, top, holes, .02)
h.door(holes[0], GD, GD, .4, glazed=True, frame=GD, knob=GO)
for (a, b), w in zip(opens[1:], holes[1:]):
    h.shopwin(w, GD, 3, GD, 2)
    p = s.box(X(a) + .06, .15, X(b) - .06, Y(550))
    f.relief(GO, p.difference(p.buffer(-.04, join_style="mitre")), .025, .035, "none")
    f.box(GD, X(a) - .05, X(b) + .05, Y(543) - .08, Y(543), -.05, .1, (4,))
for a, b in ((80, 107), (165, 190), (261, 317), (395, 428), (512, 529), (611, 628), (716, 759)):
    x0, x1 = X(a), X(b)
    f.box(GD, x0, x1, 0, Y(440), .02, .08, (0, 4))
    for y0, y1 in ((.2, Y(550)), (Y(541), Y(450))):
        p = s.box(x0 + .07, y0, x1 - .07, y1)
        f.relief(GO, p.difference(p.buffer(-.035, join_style="mitre")), .09, .095, "none")
f.cornice(GD, 0, W, Y(440), Y(433), .13, ends=False)
h.sign("THE DEVONSHIRE", X(420), X(648), Y(433), Y(412), .11, GO, .17)
f.box(GD, 0, W, Y(412), Y(405), 0, .15, (4,))
# Window boxes with their plants.
for k in range(15):
    c = .3 + k * (W - .6) / 14
    f.bump("green", c, Y(385) + .14 * ((k * 5) % 3 - 1), .55 + .06 * (k % 3), 0, .14, 5)
for k in range(4):
    f.bump("sash", .9 + k * 3.1, Y(372) + .1 * (k % 3), .07, .12, .03, 4)
for x in (440, 520, 607):
    h.lamp(x, 398, GO)
# Lanterns, the drain pipe and the hanging sign.
for x, py in ((620, 285), (55, 300)):
    c = X(x) if x > 55 else .15
    f.box(GD, c - .03, c + .03, Y(py) + .3, Y(py) + .36, 0, .14)
    f.lathe(GO, c, .12, [(.07, Y(py) - .25), (.13, Y(py) + .15)], 4)
    f.lathe(GD, c, .12, [(.16, Y(py) + .15), (.02, Y(py) + .34)], 4)
f.box(GD, X(355), X(388), Y(355), Y(270), .02, .14)
f.box(GO, X(359), X(384), Y(348), Y(277), .14, .15, (4,))
f.box(G, X(291), X(297), Y(400), Y(45), 0, .08, (4,))
f.box("sash", X(715), X(762), Y(355), Y(334), 0, .03, (4,))
h.goods(1.0, 11.5, (1.5,), ("sash", GO, "stone"), 9)
h.lights(1.0, 11.5, 2.4, -.8, 5, GO)
h.save()
