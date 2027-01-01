from block_high2 import *

C, IN = "stucco", "stucco:in"
h = Block("01", BASE | {C: (0xe6dcc0, 0, .85), IN: (0xd9c8a8, 0, .8), "wood": (0x8a4a2a, 0, .6), "gold": (0xc8a862, .3, .4),
                        "sash:board": (0x1e2022, 0, .5), "green": (0x35603a, 0, .8), "lamp": (0xffd890, 0, .4), "red": (0x7a2a20, 0, .6)},
          [(200, 458, 672, 235)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(576)
h.body(C, head, inner=IN, floor="wood", cap=0)
top = h.wins([(272, 327), (387, 421)], 305, 337)
mid = h.wins([(275, 331), (390, 426)], 376, 431)
low = h.wins([(278, 336), (394, 429)], 464, 526)
sh = s.box(X(288), .25, X(422), Y(579))
side = s.box(X(232), .05, X(280), Y(579))
flat = s.box(X(428), .05, X(453), Y(579))
h.face(C, DEEP, H, top + mid + low + [sh, side, flat])
h.glaze(top, C, 3, 1)
h.glaze(mid, C, 3, 2)
h.glaze(low, C, 3, 2)
for w in top + mid + low:
    h.hood(C, w)
    x0, y0, x1, y1 = w.bounds
    for a in (x0 - .2, x1 + .06):
        f.box(C, a, a + .14, y0, y1, 0, .05, (4,))
        f.box("stone", a - .02, a + .16, y1 - .12, y1, .05, .08, (4,))
for py, out in ((447, .1), (361, .06)):
    h.band(C, py, .14, out)
f.cornice(C, 0, W, Y(346), Y(325), .16, ends=False)
f.cornice(C, 0, W, Y(282), Y(262), .14, ends=False)
f.row(C, 0, W, .42, .16, Y(354), Y(346), 0, .1)
h.parapet(C, H)
f.box(C, X(222), X(440), Y(262), H, -.3, .03)
for a in (235, 420):
    f.box(C, X(a), X(a + 22), H, H + .3, -.4, .02)
# The hanging board with gold characters between the windows.
f.box("red", X(362), X(378), Y(520), Y(455), .02, .1)
for k in range(5):
    y = Y(466 + k * 12)
    f.box("gold", X(365), X(375), y - .02, y + .02, .1, .112, (4,))
    f.box("gold", X(369), X(371), y - .09, y + .03, .1, .11, (4,))
# Boards and canopy.
f.box("sash:board", X(236), X(452), Y(560), Y(527), -.05, .08)
h.sign("GOPAL'S", X(292), X(364), Y(551), Y(532), .085, "gold", .14)
h.awning("sash:board", X(205), X(450), Y(556), Y(562), .9, .22)
f.box("sash:board", X(205), X(236), Y(563), Y(531), .02, .14)
h.sign("GOPAL'S", X(206), X(235), Y(547), Y(535), .142, "sash", .16)
# Shop window, the two doors.
h.shopwin(sh, C, 4, "sash:board", 1)
h.door(side, C, "sash:board", .4, -.25, True, "sash:board")
h.door(flat, C, "wood", .45)
for a, b in ((200, 232), (281, 287), (453, 458)):
    f.box(C if a > 300 else "sash:board", X(a), X(b), 0, head, 0, .06)
f.box("sash:board", X(232), X(426), 0, .25, -.1, .08)
h.pots(X(292), X(418), .25, 9, -.28)
f.box("stone", X(205), X(455), -.14, .04, -.05, .12)
# Inside.
for k in range(4):
    c = .9 + k * 1.4
    h.cafe(c, -1.0 - .3 * (k % 2), "sash")
h.goods(1.0, 5.6, (1.5, 2.0), ("wood", "gold", "red", "green"), 12)
h.counter(3.6, 5.6)
h.lights(.6, W - .6, 2.4, -.9, 5)
h.chimneys(C, H)
h.save()
