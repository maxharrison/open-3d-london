from block import *

B, S, IN = "brick", "stone", "stucco:in"
D = "iron"
h = Block("74", BASE | {B: (0x7c4a3c, 0, .9), IN: (0xc9a478, 0, .8), "wood": (0x5a3c28, 0, .7), "gold": (0xe8c840, .1, .5),
                        "lamp": (0xffc060, 0, .4), "brick:dark": (0x5e372d, 0, .9)}, [(166, 550, 775, 185)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(568)
main = Y(262)
h.j["roofs"][0]["height"] = main
h.H = main
h.body(B, head, inner=IN, floor="wood")
h.H = H
h.use(0)
f = h.f
bay1, bay2 = h.rect(222, 390, 475, 563), h.rect(222, 390, 335, 412)
gw = [h.rect(437, 503, 270, 335), h.rect(437, 503, 405, 477), h.rect(436, 466, 535, 600), h.rect(474, 503, 535, 600)]
door = s.box(X(420), .05, X(525), Y(657))
win = s.box(X(232), .55, X(390), Y(648))
sdoor = s.box(X(176), .05, X(224), Y(648))
h.face(B, head, main, [bay1, bay2, *gw[:2], *gw[2:]])
# The two bays, canted, with slim white columns.
for w in (bay1, bay2):
    x0, h0, x1, h1 = w.bounds
    f.reveal(B, w, -.25, 0)
    f.relief("glass", w, -.25, -.25, "none")
    cut = (x0 + .28, x1 - .28)
    for a, b in ((x0, cut[0]), (cut[0], cut[1]), (cut[1], x1)):
        for k in range(1, 5 if b - a > 1 else 1):
            c = a + (b - a) * k / (5 if b - a > 1 else 1)
            f.box("sash", c - .025, c + .025, h0, h1, -.25, -.2, (4,))
    f.box("sash", x0, x1, h0 + (h1 - h0) * .68, h0 + (h1 - h0) * .68 + .05, -.25, -.19, (4,))
    for c in (x0 + .06, cut[0], cut[1], x1 - .06):
        f.lathe("sash", c, -.08, [(.06, h0), (.045, h1 - .1), (.07, h1)], 4)
    f.box("sash", x0 - .1, x1 + .1, h0 - .12, h0, -.2, .1)
    f.box("sash", x0 - .1, x1 + .1, h1, h1 + .2, -.2, .09)
f.box("brick:dark", X(215), X(397), Y(450), Y(420), 0, .07)
# The gable bay.
for w in gw[:2]:
    h.win(w, B, 3, 2, -.14, S)
    h.lintel(S, w, .24, .06, .16)
f.box("brick:dark", X(430), X(510), Y(357), Y(340), 0, .08)
for py in (443, 280):
    h.band(B, py, .14, .08, X(395), W)
    h.band(B, py, .14, .08, 0, X(215))
g = s.Polygon([(X(397), main), (X(548), main), (X(548), Y(230)), (X(520), Y(228)), (X(516), Y(205)), (X(495), Y(188)), (X(470), Y(183)),
               (X(445), Y(190)), (X(428), Y(208)), (X(422), Y(228)), (X(397), Y(230))])
f.relief(B, g.buffer(.005, join_style="mitre").simplify(.02), -.35, 0)
f.box(S, X(428), X(515), Y(262), Y(245), 0, .1)
# Stone oriel with its scrolled head over the date.
oriel = s.Polygon([(X(397), Y(652)), (X(548), Y(652)), (X(548), Y(540)), (X(520), Y(540)), (X(545), Y(515)), (X(520), Y(490)), (X(500), Y(505)),
                   (X(470), Y(482)), (X(440), Y(505)), (X(420), Y(490)), (X(395), Y(515)), (X(425), Y(540)), (X(397), Y(540))])
f.relief(S, oriel.difference(s.union_all([*gw[2:], s.box(door.bounds[0], 0, door.bounds[2], door.bounds[3])])), 0, .07)
for w in gw[2:]:
    h.win(w, S, 1, 2, -.1, None)
for py, out in ((605, .12), (548, .11), (640, .12)):
    f.box(S, X(396), X(548), Y(py + 5), Y(py - 5), .05, out)
h.sign("1905", X(440), X(505), Y(630), Y(615), .075, D, .16)
h.sign("12-14 DENMAN STREET", X(423), X(522), Y(652), Y(643), .075, D, .14) if False else None
f.box("sash", X(432), X(512), Y(652), Y(643), .06, .075, (4,))
# Ground floor.
h.face(S, DEEP, head, [door, s.box(X(168), 0, X(395), Y(645))])
h.face(D, 0, Y(645), [win, sdoor, s.box(X(395), 0, W, 99)], .01, 0, X(397))
h.shopwin(win, D, 5)
h.door(sdoor, D, D, .4, -.2, True, D)
f.reveal(S, door, -.5, 0)
h.door(s.box(door.bounds[0], .05, door.bounds[2], door.bounds[3] - .02), S, D, .45, -.5, True, D)
for a, b in ((400, 420), (527, 545)):
    f.box(S, X(a), X(b), 0, Y(652), .02, .1)
f.box(D, X(168), X(395), Y(645), head, -.2, .05)
h.sign("DIRTY BONES", X(247), X(322), Y(610), Y(591), .1, D, .15) if False else None
f.box("gold", X(230), X(340), Y(618), Y(586), .05, .08)
h.sign("DIRTY BONES", X(234), X(336), Y(614), Y(590), .085, D, .14)
h.awning(D, 0, X(396), Y(628), Y(644), .6, .14)
f.box("gold", X(528), X(543), Y(686), Y(668), .05, .12)
h.lights(X(225), X(390), Y(660), -.6, 5)
h.cafe(X(270), -1.1)
h.counter(X(200), X(380), d=-2.3)
h.goods(X(200), X(380), (1.5, 2.0), ("wood", "gold", "sash"), 3)
h.parapet(B, main, S)
h.chimneys(B, H)
h.save()
