from block import *

B, S, IN = "brick", "stone", "stucco:in"
N = "sash:navy"
h = Block("94", BASE | {B: (0x6e5a44, 0, .9), "brick:red": (0x8a4e3c, 0, .9), IN: (0xcdb794, 0, .8), N: (0x1e2c40, 0, .6),
                        "wood": (0xb08050, 0, .7), "lamp": (0xffc060, 0, .4)}, [(122, 410, 590, 118)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(413)
h.body(B, head, inner=IN, floor="wood")
ups = [h.rect(a, b, y0, y1) for y0, y1, xs in ((316, 405, ((190, 240), (297, 348))), (178, 262, ((182, 232), (290, 343)))) for a, b in xs]
h.face(B, head, H, ups)
for w in ups:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 1, 2, -.14, S)
    f.relief("sash", w.buffer(.07, join_style="mitre").difference(w), -.01, .03)
    f.box("wood", x0 + .07, x1 - .07, y0 + (y1 - y0) * .1, y1 - .07, -.135, -.125, (0, 1, 2, 3, 5))
    for k in range(1, 6):
        y = y0 + (y1 - y0) * k / 6.5
        f.box("sash", x0 + .07, x1 - .07, y, y + .025, -.125, -.115, (0, 1, 3, 4, 5))
    f.relief("brick:red", s.Polygon([(x0 - .07, y1 + .07), (x1 + .07, y1 + .07), (x1 + .22, y1 + .33), (x0 - .22, y1 + .33)]), .006, .016, "none")
h.parapet(B, H, S)
f.cornice("sash", 0, W, Y(416), Y(398), .14, ends=False)
# Roof terrace rail, set back.
f.railing("sash", .1, W - .1, H + .07, H + 1.1, -.4, .45)
# Navy shop front.
win = s.box(X(181), Y(553), X(288), Y(470))
door = s.box(X(302), .05, X(352), Y(462))
flat = s.box(X(362), .05, X(398), Y(478))
h.face(N, DEEP, head, [win, door, flat])
h.shopwin(win, N, 4, "sash", 3)
h.door(door, N, N, .35, -.35, True, N)
h.door(flat, N, N, .35, -.2, False, N)
for a, b in ((142, 174), (404, 420)):
    f.box(N, max(X(a), 0), min(X(b), W), 0, Y(455), 0, .08)
    f.box(N, max(X(a), 0), min(X(b), W), Y(455), Y(416), 0, .14)
f.box(N, X(181), X(288), .05, Y(558), 0, .04)
f.cornice(N, 0, W, Y(465), Y(455), .1, ends=False)
h.sign("NICO DIDONNA", X(182), X(318), Y(450), Y(430), .03, "sash", .13)
f.relief("sash", s.Point(X(372), Y(440)).buffer(.13, quad_segs=2), .02, .04)
h.goods(X(185), X(290), (1.0, 1.5, 2.0), ("wood", S, "sash"), 5)
h.table(X(235), -.9)
h.lights(X(185), X(390), head - .3, -.9, 3)
h.chimneys(B, H)
h.save()
