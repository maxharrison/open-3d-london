from mine_h1 import *

M, B, R, D = "brick:meard", "brick", "brick:red", "sash:dark"
h = Block("24", MATS | {M: (0x4f443d, 0, .95), "brick:blind": (0x463d37, 0, .95), B: (0x6e4236, 0, .9), R: (0x8c4434, 0, .9),
                        D: (0x17191a, 0, .6), "green": (0x35532c, 0, .85), "red": (0xa02c30, 0, .7)},
          [(105, 722, 852, 100), (195, 490, 815, 165)], 14.0)
H, head = 14.0, 3.0
f, X, Y, W = view(h)
h.body(M, head, inner=IN, floor="wood")


def arch(x0, x1, y0, y1, rise=.22):
    m = (x0 + x1) / 2
    return s.Polygon([(x0, y0), (x1, y0), (x1, y1 - rise), (m + (x1 - m) * .5, y1 - rise * .25), (m, y1), (m - (m - x0) * .5, y1 - rise * .25), (x0, y1 - rise)])


blind = [arch(X(a), X(b), Y(u), Y(t)) for a, b, t, u in ((190, 250, 296, 418), (346, 412, 260, 382), (514, 598, 200, 336),
                                                         (202, 264, 484, 604), (356, 426, 455, 598), (532, 614, 418, 574))]
h.face(M, DEEP, H, blind)
for w in blind:
    f.reveal(R, w, -.12, 0)
    f.relief("brick:blind", w, -.12, -.12, "none")
    x0, y0, x1, y1 = w.bounds
    f.relief(R, w.buffer(.24, join_style="mitre", mitre_limit=1.5).simplify(.05).difference(w).intersection(s.box(0, y0, W, 99)), .012, .012, "none")
f.box("stone", 0, W, 0, .55, 0, .05, (0, 4))
f.box("sash", X(152), X(212), Y(648), Y(627), 0, .03)
f.box("stone", X(167), X(189), Y(620), Y(588), 0, .03)
h.parapet(M, H)
for x in (X(195), X(400), X(600)):
    f.box("iron", x - .06, x + .06, .15, .3, .05, .07)

# Dean Street: a house of about 1730.
f, X, Y, W = view(h, 1)
cols = ((225, 268), (312, 355), (398, 443))
ups = [arch(X(a), X(b), Y(u), Y(t), .14) for t, u in ((240, 306), (370, 459), (515, 612)) for a, b in cols]
low = [arch(X(a), X(b), .9, Y(668), .14) for a, b in ((228, 265), (308, 348))]
door = s.box(X(388), .35, X(424), 2.75)
h.face(B, head, H, ups)
h.face("brick:meard", DEEP, head, low + [door])
for w in ups + low:
    h.win(w, B if w.bounds[1] > 3 else M, 3, 2, -.08, "stone" if w.bounds[1] < 3 else None)
    x0, y0, x1, y1 = w.bounds
    f.box(R, x0 - .07, x1 + .07, y1, y1 + .26, 0, .02, (4,))
    if y0 > 3:
        f.box("stone", x0 - .05, x1 + .05, y0 - .08, y0, -.03, .06, (0, 4))
f.cornice(R, 0, W, Y(342), Y(315), .14, ends=False)
h.parapet(B, H)
h.door(door, M, D, .35, -.3, False, D)
for a, b in ((372, 388), (426, 442)):
    f.box("stone", X(a), X(b), .35, 2.85, 0, .08)
f.box("stone", X(368), X(448), 2.85, 3.15, 0, .07)
f.cornice("stone", X(364), X(452), 3.15, 3.35, .15)
for k in range(2):
    f.box("stone", X(380), X(436), -.1, .18 * (k + 1), -.3, .14 - .07 * k)
f.railing("iron", 0, X(372), 0, 1.15, .32)
f.railing("iron", X(446), W, 0, 1.15, .32)
for k, (a, py) in enumerate(((225, 625), (252, 640), (285, 630), (310, 618), (336, 628), (360, 645), (215, 720), (245, 745), (290, 750), (355, 735), (300, 655), (270, 700))):
    f.relief("green", s.Point(X(a), Y(py)).buffer(.45 if py > 700 else .28, quad_segs=2), .06, .06, "none")
    if k % 3 == 1:
        f.box("red", X(a) + .05, X(a) + .15, Y(py) + .05, Y(py) + .15, .1, .14, (0, 1, 3, 4, 5))
f.beam("iron", (.05, 0), (.05, H - .4), .1, .08, .05)
for c in h.j["chimneys"]:
    f.box(B, 0, .9, H - .3, c["top"] - .25, -5.4, -4.6, (0,))
    f.box(R, .15, .35, c["top"] - .25, c["top"] + .1, -5.1, -4.9, (0,))
h.save()
