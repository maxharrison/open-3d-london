from h6_h6 import *
lean()
P, Y1, D, C, BR = "stucco", "brick", "sash:dark", "stucco:cream", "brick:dark"
h = Block("132", BASE | {P: (0xd3cbb8, 0, .85), Y1: (0xa98d5a, 0, .9), BR: (0x86683f, 0, .9), D: (0x1b1c1e, 0, .5), C: (0xe6ddc6, 0, .8),
                         "stucco:in": (0xd9b98a, 0, .8), "wood": (0x7a5434, 0, .7), "lamp": (0xffc060, 0, .4), "stone:grey": (0x4e4f4e, 0, .8)},
          [(240, 1112, 688, 175)], 11.3)
h.keep = ()
X, Y = h.X, h.Y
head = Y(537)
a, b, c, W = X(505), X(715), X(942), h.W
h.parts(head, [(0, a, Y(218), P, "slate"), (a, b, 11.3, Y1, "slate"), (b, c, 11.3, Y1, "slate"), (c, W, Y(190), Y1, "slate")], inner="stucco:in", floor="wood")
h.use(0)
f = h.f
# The pale house.
ws = [h.rect(p, q, y0, y1) for y0, y1 in ((278, 316), (370, 430), (476, 538)) for p, q in ((322, 352), (413, 446))]
for w in ws:
    flat(h, w, 2, 1)
skin(h, P, head, Y(218), [], 0, a)
# The two brick houses.
for lo, hi, xs in ((a, b, [(541, 584), (641, 685)]), (b, c, [(764, 807), (857, 901)])):
    up = [h.rect(p, q, y0, y1) for y0, y1 in ((254, 306), (349, 413)) for p, q in xs]
    low = [h.rect(p + 2, q, 458, 528) for p, q in xs]
    skin(h, Y1, head, 11.3, [], lo, hi)
    for w in up + low:
        flat(h, w, 2, 1)
    for w in low:
        x0, y0, x1, y1 = w.bounds
        f.relief("iron", s.box(x0 - .1, y0 + 1.0, x1 + .1, y0 + 1.06).union(s.union_all([s.box(x0 - .1 + k * (x1 - x0 + .17) / 2, y0, x0 - .07 + k * (x1 - x0 + .17) / 2, y0 + 1.01) for k in range(3)])), .06, .06, "none")
    f.box(D, lo, hi, 11.3, 11.4, -.35, .05)
# The stair of glass.
stair = s.box(X(983), Y(524), X(1064), Y(247))
skin(h, Y1, head, Y(190), [], c, W)
flat(h, stair, 8, 3)
h.band(C, 203, .14, .08, c, W)
f.box(C, X(955), X(1070), Y(200), Y(108), -1.6, -.8, (0,))
f.relief("glass", s.box(X(990), Y(195), X(1045), Y(125)), -.78, -.78, "none")
f.box("stone:grey", X(950), X(1075), Y(108), Y(100), -1.7, -.6)
for p in (500, 712, 945, 1096):
    f.box(D, X(p), X(p) + .11, head, Y(208), 0, .1, (0, 4))
f.box(Y1, X(722), X(743), 11.1, Y(132), -1.0, -.5, (0,))
# Ground floors.
m1 = shop(h, 275, 335, 655, 590, P, 2, C)
md = door(h, 340, 382, 590, P, C, glazed=True)
m2 = shop(h, 390, 458, 655, 590, P, 3, C)
h.face(P, DEEP, head, [m1, md, m2], s0=0, s1=a)
board(h, 245, 478, 558, 584, "stone", "MAKI NORI", D, .03, (300, 420))
s1_ = shop(h, 538, 570, 652, 590, C, 2, C)
sd = door(h, 576, 660, 590, C, C, glazed=True, light=.45)
s2_ = shop(h, 668, 705, 652, 590, C, 2, C)
h.face(C, DEEP, head, [s1_, sd, s2_], s0=a, s1=b)
board(h, 516, 714, 547, 567, C, "SUSHI BAR", D, .02)
d1 = door(h, 755, 792, 590, D, D, glazed=True, light=.4)
w3 = shop(h, 798, 872, 648, 567, D, 3, D)
d2 = door(h, 877, 930, 570, D, D)
h.face(D, DEEP, head, [d1, w3, d2], s0=b, s1=c)
za = door(h, 1008, 1062, 570, Y1, D, glazed=True, light=.35)
zb = door(h, 946, 966, 575, Y1, D, glazed=True)
zc = shop(h, 1085, 1103, 665, 570, Y1, 1, D)
h.face(Y1, DEEP, head, [za, zb, zc], s0=c, s1=W)
board(h, 940, 1112, 536, 563, "stone:grey", "Z HOTELS", "sash", .02, (990, 1070))
h.save()
