from more_r3 import *

B, C, N, D = "brick", "stucco", "sash:blue", "sash:black"
h = K("74", BASE | {B: (0x85493a, 0, .9), "brick:arch": (0x5a2a20, 0, .9), C: (0xcbb29c, 0, .85), N: (0x24468c, 0, .5), D: (0x1a1b1e, 0, .5), "red": (0xb4282a, 0, .7),
                    "wood": (0x6b452c, 0, .7), "green": (0x5d7344, 0, .8)}, [(133, 510, 835, 95)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head, top = Y(672), Y(612)
h.body(B, head, floor="wood")
cols = [(190, 226), (267, 304), (334, 375), (415, 461)]
f1, f2, f3, f4 = (h.wins(cols, a, b) for a, b in ((540, 606), (394, 465), (265, 321), (146, 200)))
h.face(B, top, Y(240), f1 + f2 + f3)
h.face(C, Y(240), H, f4)
h.glaze(f1 + f2, B, 1, 2)
h.glaze(f3, B, 2, 2)
h.glaze(f4, C, 1, 2)
for w in f2 + f3:
    x0, _, x1, y1 = w.bounds
    f.box("stone", x0 - .1, x1 + .1, y1, y1 + .1, 0, .04, (4,))
# Round brick arches over two floors, with white keystones and a light pattern.
spring = [(py, [(208, .58, .6), (285, .55, .6), (354, .55, .6), (438, .62, .62)]) for py in (378,)] + [(528, [(207, .6, .6), (319, 1.38, .82), (437, .66, .66)])]
for py, arches in spring:
    y = Y(py)
    h.stripes("stone", [(0, W)], [y - .05], .17, .035)
    for p, half, rise in arches:
        c = X(p)
        h.ring("brick:arch", c, half, y + .04, rise, .15, .13, 10 if half > 1 else 8)
        h.keystone("stone", c, y + rise - .06, y + rise + .42, .22, .11)
        for a, b in (((.3, .07), (.1, .2)) if half < 1 else ((.62, .07), (.34, .17))):
            f.relief("stone", s.box(c - a, y + .3 - b, c + a, y + .3 + b), .02, .02, "none")
h.stripes("stone", [(0, W)], [Y(246)], .2, .03)
# The dark bracket cornice below the top floor.
f.box(D, 0, W, Y(234), Y(224), 0, .1, (4,))
f.row(D, 0, W, .36, .16, Y(224), Y(208), 0, .24)
f.box(D, 0, W, Y(208), Y(199), 0, .34, (4,))
h.parapet(C, H, C)
h.chimneys(B, H)
for w in f1:
    for k in range(3):
        f.bump("green", w.bounds[0] + .15 + k * .25, w.bounds[1] + .06, .17, .0, .16, 4)
# Black shop on the left, blue doors on the right.
m = X(357)
door, win = s.box(X(180), .05, X(232), 2.75), s.box(X(243), .5, X(350), 2.9)
flat, gate = s.box(X(368), .05, X(409), Y(668)), s.box(X(441), .05, X(499), Y(664))
h.face(D, DEEP, top, [door, win], 0, 0, m)
h.face(N, DEEP, top, [flat, gate], 0, m, W)
h.door(door, D, "wood", .4, -.2, True, D)
h.shopwin(win, D, 3, D)
h.door(flat, N, N, .9, -.18, frame=N)
h.door(gate, N, N, .7, -.38, frame=N)
for a, b in ((357, 366), (411, 439), (501, 510)):
    f.box(N, X(a), X(b), 0, head + .1, 0, .09, (4,))
f.box(N, m, W, head + .1, top, 0, .1, (4,))
f.box(D, 0, m, head, top, 0, .1, (4,))
f.box(D, 0, W, top - .06, top + .08, 0, .15, (4,))
h.sign("BONE DADDIES", X(172), X(318), Y(660), Y(638), .1)
h.awning("red", .1, X(350), Y(680), Y(712), 1.0, .22)
h.counter(1.3, 3.0, "wood", "red")
h.cafe(3.6, -.9)
h.goods(1.2, 4.4, (1.5, 2.0), ("red", "sash", "wood"), 7)
h.save()
