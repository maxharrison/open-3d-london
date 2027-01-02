from block import *

B, S, IN = "brick", "stone", "stucco:in"
D = "iron"
h = Block("83", BASE | {B: (0x7a6250, 0, .9), S: (0x9a968c, 0, .8), IN: (0x8c8478, 0, .8), "sash:dark": (0x17191c, 0, .5),
                        "wood": (0x5a4634, 0, .7), "lamp": (0xffa830, 0, .4)}, [(137, 940, 870, 60)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(690)
h.body(B, head, inner=IN, floor=S)
top = h.rect(180, 888, 112, 232)
strips = [h.rect(a, b, 250, 660) for a, b in ((175, 257), (295, 377), (418, 500), (545, 627), (672, 757), (805, 893))]
h.face(B, head, H, [top, *strips])
# The ribbon of windows under the roof.
h.win(top, B, 1, 1, -.15, None)
x0, y0, x1, y1 = top.bounds
for k in range(1, 17):
    c = x0 + (x1 - x0) * k / 17
    f.box("sash", c - .025, c + .025, y0, y1, -.14, -.1, (0, 1, 4))
for px in (398, 648):
    f.box("sash", X(px - 9), X(px + 9), y0, y1, -.14, -.08, (4,))
f.box("sash", x0 - .08, x1 + .08, y1, y1 + .08, 0, .05)
f.box("sash", x0 - .08, x1 + .08, y0 - .08, y0, 0, .08)
for w in strips:
    x0, y0, x1, y1 = w.bounds
    f.reveal(B, w, -.14, 0)
    f.relief("glass", w, -.14, -.14, "none")
    f.relief("sash", w.buffer(.08, join_style="mitre").difference(w), 0, .04)
    for k in (1, 2):
        c = x0 + (x1 - x0) * k / 3
        f.box("sash", c - .017, c + .017, y0, y1, -.14, -.11, (0, 1, 4))
    for i, py in enumerate((330, 408, 492, 553, 607)):
        t = .045 if py in (408, 553) else .018
        f.box("sash", x0, x1, Y(py) - t, Y(py) + t, -.14, -.1 if t > .02 else -.115, (3, 4, 5))
h.parapet(B, H, S)
# Canopy, glazed ground floor and the two doors.
f.box(S, 0, W, Y(702), Y(690), -.1, .15)
glass = s.box(X(297), .05, X(767), Y(733))
ld, rd = s.box(X(178), .05, X(232), Y(733)), s.box(X(828), .05, X(913), Y(725))
h.face("sash:dark", 0, head, [glass, ld, rd, s.box(0, 0, X(165), 99), s.box(X(915), 0, W, 99)], .0, X(165), X(915))
h.face(S, DEEP, head, [s.box(X(165), 0, X(915), 99)])
f.box(S, X(232), X(297), 0, head, 0, .03)
f.box(S, X(767), X(828), 0, head, 0, .03)
h.shopwin(glass, "sash:dark", 7, D)
h.door(ld, "sash:dark", D, .4, -.2, True, D)
h.door(rd, "sash:dark", D, 0, -.2, False, D)
h.sign("DAILY PAPER", X(455), X(590), Y(727), Y(712), .03, "sash", .14)
for c in (401, 646):
    f.lathe(S, X(c), .02, [(.16, 0), (.16, Y(731))], 8)
for a, b in ((200, 397), (650, 828)):
    f.railing(D, X(a), X(b), .02, 1.05, .12, .3)
for a in (360, 411, 630, 665):
    f.box("lamp", X(a), X(a + 32), Y(772), Y(744), -.6, -.55, (0, 1, 3, 4, 5))
for c in (330, 730):
    h.table(X(c), -1.1)
h.goods(X(300), X(760), (1.2, 2.0), ("wood", S, "sash"), 2)
h.lights(X(300), X(760), head - .25, -1.0, 3)
h.chimneys(B, H)
h.save()
