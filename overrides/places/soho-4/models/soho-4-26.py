from block import *

B, D = "brick", "brick:dark"
h = Block("26", BASE | {B: (0x7e4133, 0, .9), D: (0x5e3027, 0, .9), "stone": (0xa98f7e, 0, .8), "wood": (0x17201d, 0, .5),
                        "red": (0x53231f, 0, .6), "lamp": (0xffd080, 0, .4), "in": (0x4a3a2c, 0, .9), "white": (0xe4e2da, 0, .7)},
          [(143, 430, 882, 75)], 15.2)
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = h.H, Y(650)
h.H = Y(215)
h.body(B, head, inner="in", floor="wood")
h.H = H
t = np.linspace(0, np.pi, 9)
arch = s.Polygon([(X(200), Y(640)), (X(357), Y(640)), *zip(X(278.5) + (X(357) - X(200)) / 2 * np.cos(t), Y(622) + (Y(562) - Y(622)) * np.sin(t))])
a1 = h.wins([(212, 265), (295, 349)], 388, 468)
a2 = h.wins([(213, 266), (297, 351)], 255, 320)
h.face(B, head, Y(215), [arch] + a1 + a2)
h.win(arch, B, 6, 3, -.18, "stone", "white", False)
for a in (221, 250, 278, 307, 336):
    f.box("white", X(a) - .025, X(a) + .025, Y(640), Y(592), -.18, -.12)
f.box("white", X(202), X(355), Y(594), Y(588), -.18, -.12)
h.glaze(a1 + a2, B, 3, 3, wood="white")
for w in a1 + a2:
    f.box(D, w.bounds[0], w.bounds[2], w.bounds[3], w.bounds[3] + .2, 0, .03, (0, 1, 3, 4, 5))
for k in (.12, .34):
    ring = arch.buffer(k, quad_segs=2).difference(arch.buffer(k - .14, quad_segs=2)).intersection(s.box(0, Y(622), W, 99))
    f.relief(D if k < .2 else B, ring, 0, .04 if k < .2 else .06)
f.box("stone", X(272), X(285), Y(550), Y(530), 0, .13)
for py, dp in ((522, .14), (497, .24), (352, .16), (338, .1), (232, .18)):
    f.cornice(D, 0, W, Y(py), Y(py - 14), dp, ends=False)
for a, b in ((143, 175), (398, 430)):
    for lo, hi in ((650, 525), (483, 355), (338, 235)):
        f.box(D, X(a), X(b), Y(lo), Y(hi), 0, .07)
f.box(D, X(270), X(290), Y(475), Y(380), 0, .06)
f.box(D, X(270), X(290), Y(326), Y(250), 0, .06)
# The curved gable with its window.
pts = [(143, 215), (143, 150), (168, 150), (184, 145), (186, 85), (200, 80), (212, 62), (228, 38), (232, 8), (340, 8), (345, 38), (362, 60), (385, 70), (392, 100), (392, 120), (430, 125), (430, 215)]
gable = s.Polygon([(X(a), Y(b)) for a, b in pts])
gw = h.rect(258, 306, 128, 180)
f.relief(B, gable.difference(gw), 0, 0, "none")
f.relief(B, gable, -.45, 0, "all", False)
f.relief(B, gable, -.45, -.45, "none") if False else None
f.relief(D, gable.difference(gable.buffer(-.18, join_style="mitre")).intersection(s.box(0, Y(150), W, 99)), 0, .08)
h.win(gw, B, 3, 2, -.18, "stone", wood="white", split=False)
h.lintel("stone", gw, .18, .06)
for py in (185, 112):
    f.box("stone", X(188), X(390), Y(py), Y(py) + .1, 0, .1)
for a in (143, 405):
    f.box(D, X(a), X(a + 25), Y(215), Y(150), 0, .1)
# The dark pub front and the red pier.
door = s.box(X(150), .04, X(192), Y(700))
wins = [s.box(X(a), Y(830), X(b), Y(705)) for a, b in ((205, 262), (272, 330), (340, 388))]
h.face("wood", DEEP, Y(662), wins + [door])
h.door(door, "wood", "wood", .4, frame="wood")
for w in wins:
    h.win(w, "wood", 2, 1, -.16, None, "wood", False, "clear")
    x0, _, x1, _ = w.bounds
    f.box("wood", x0, x1, .15, Y(838), 0, .05)
f.box("red", X(394), X(428), 0, Y(695), 0, .12)
f.box("stone", X(394) - .02, X(428) + .02, 0, .35, 0, .14)
f.box("red", X(390), X(430), Y(695), Y(672), 0, .14)
f.box("wood", 0, W, Y(690), Y(658), 0, .08)
f.cornice("wood", 0, W, Y(662), Y(643), .15, ends=False)
f.pediment(D, X(390), W, Y(643), .45, 0, .08)
# The street name plate and the lamp.
f.box("white", X(143), X(182), Y(632), Y(608), 0, .04)
h.sign("BEAK STREET", X(145), X(180), Y(620) - .05, Y(620) + .05, .045, "iron", .18) if False else None
f.beam("iron", (X(392), Y(642)), (X(403), Y(598)), .04, .04, .08)
f.lathe("lamp", X(403), .08, [(.07, Y(594)), (.15, Y(572)), (.1, Y(566))], 6)
f.lathe("iron", X(403), .08, [(.17, Y(566)), (.02, Y(555))], 6)
h.goods(.6, 3.4, (1.5,), ("red", "white"), 4)
h.chimneys(B, H - 2.3)
h.save()
