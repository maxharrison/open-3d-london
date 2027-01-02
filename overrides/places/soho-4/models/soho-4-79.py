from extra_r6 import *

B, R, P, T, C, D = "brick", "brick:red", "sash", "sash:teal", "stucco", "sash:dark"
h = Big("79", BASE | {B: (0x705a42, 0, .9), R: (0x7a4a3a, 0, .9), P: (0xe6e3da, 0, .6), T: (0x2c6470, 0, .6), C: (0xcdc8b4, 0, .8), D: (0x231f1e, 0, .6),
                      "stone": (0x57483f, 0, .8), "in": (0xb3946a, 0, .8), "wood": (0x6e4428, 0, .7), }, [(183, 1455, 740, .0177)], 12.5)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, 12.5
S = "stone"
head = Y(512)
h.keep = ("in",)
h.mass(B, head, [(-1, 60, H - .3)], floor="slate")
piers = ((183, 215), (450, 482), (630, 662), (856, 888), (1108, 1142), (1424, 1455))
pairs = (((262, 325), (348, 415)), ((507, 549), (566, 611)), ((700, 748), (763, 813)), ((927, 978), (998, 1050)), ((1212, 1262), (1292, 1345)))
arch = ((276, 418), (513, 612), (698, 810), (924, 1040), (1208, 1325))
second = [[h.rect(a, b, 248, 328) for a, b in p] for p in pairs]
third = [[h.rect(a, b, 100, 166) for a, b in p] for p in pairs]
first = [ell((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, Y(500), Y(440), Y(410), 6) for a, b in arch]
h.face(B, head, H, [w for p in second for w in p] + first)
for w in [w for p in second + third for w in p]:
    x0, y0, x1, y1 = w.bounds
    back = .02 if y0 > Y(200) else -.14
    if back < 0:
        f.reveal(R, w, back, 0)
    h.flat(P, w, back)
    for a, b in ((y0 + .06, (y0 + y1) / 2 - .03), ((y0 + y1) / 2 + .03, y1 - .06)):
        h.flat("glass", s.box(x0 + .06, a, x1 - .06, b), back + .012)
for k in range(5):
    for p, up in ((second[k], False), (third[k], True)):
        x0, y0, x1, y1 = p[0].bounds[0], p[0].bounds[1], p[1].bounds[2], p[0].bounds[3]
        f.box(P, x0 - .22, x1 + .2, y0 - .1, y0, -.05, .12, (1, 4))
        h.flat(S, s.box(x0 - .1, y0 - .28, x1 + .08, y0 - .1), .03)
        h.flat(R, s.box(p[0].bounds[2], y0, p[1].bounds[0], y1), .015)
        if up:
            for w in p:
                h.flat(R, s.box(w.bounds[0] - .1, y1, w.bounds[2] + .1, y1 + .2), .015)
        else:
            h.flat(P, s.box(x0 - .28, y1 + .03, x1 + .22, y1 + .25), .05)
    w = first[k]
    h.mwin(w, R, (.33, .67), (.55,), P, .1, .08, -.18)
    x0, _, x1, _ = w.bounds
    c = (x0 + x1) / 2
    f.relief(R, ell(c, (x1 - x0) / 2 + .26, Y(455), Y(440), Y(410) + .28, 6).difference(w), .03, .03, "none")
    f.box(P, w.bounds[0] - .2, w.bounds[2] + .2, Y(500) - .1, Y(500), -.05, .12, (0, 4))
for y in (355, 190):
    f.cornice(S, 0, W, Y(y + 8), Y(y - 8), .16, ends=False)
f.cornice(S, 0, W, Y(62), Y(34), .26, ends=False)
f.box(S, 0, W, H - .12, H + .05, -.55, .1)
for a, b in piers:
    a, b = X(a), min(X(b), W)
    f.box(R, a, b, head, H + .2, 0, .15, (0, 4))
    for y in (355, 190):
        f.box(S, a - .04, b + .04, Y(y + 9), Y(y - 9), .1, .26, (1, 4))
    f.box(S, a - .05, b + .05, H - .35, H + .28, -.3, .24)
# The row of shops. Each has its own colour between the piers.
e = [0, X(454), X(662), X(858), X(1122), W]
bear = s.box(X(222), .1, X(446), Y(566))
local, lodge = s.box(X(490), .75, X(628), Y(585)), None
passage = s.box(X(668), .02, X(846), Y(548))
shut = s.box(X(890), .15, X(1090), Y(568))
door, above, agent = s.box(X(1142), .1, X(1184), Y(606)), s.box(X(1142), Y(600), X(1190), Y(562)), s.box(X(1202), .95, X(1408), Y(556))
h.face(D, DEEP, head, [bear], s0=e[0], s1=e[1])
h.face(D, DEEP, head, [local], s0=e[1], s1=e[2])
h.face(D, DEEP, head, [passage], s0=e[2], s1=e[3])
h.face(T, DEEP, head, [shut], s0=e[3], s1=e[4])
h.face(C, DEEP, head, [door, above, agent], s0=e[4], s1=e[5])
f.cornice(S, 0, X(856), Y(520), Y(504), .24, ends=False)
f.cornice(T, X(856), X(1122), Y(520), Y(504), .24)
f.cornice(C, X(1122), W, Y(520), Y(504), .24)
# Italian Bear Chocolate, open to the street under a white awning.
h.mwin(bear, D, (.25, .5, .75), (), D, .08, .06, -.2, glass="clear")
f.box(D, X(200), X(448), Y(562), Y(520), 0, .12, (4,))
h.sign("ITALIAN BEAR CHOCOLATE", X(225), X(430), Y(551), Y(528), .12, P, .17)
h.awning(P, X(192), X(446), Y(563), 2.35, 1.5, .15)
for a in (390,):
    h.cafe(X(a), -.9, "wood")
h.goods(X(225), X(440), (1.5,), ("wood", R, P, D), 6)
# Broadwick Local, with its name on the edge of the awning.
h.mwin(local, D, (.6,), (), D, .05, .05, -.15, glass="clear")
f.box(D, X(486), X(630), Y(560), Y(522), 0, .1, (4,))
h.awning(P, X(482), X(634), Y(566), 2.75, .8, .32)
h.sign("BROADWICK LOCAL", X(486), X(630), 2.46, 2.72, .8, D, .15)
h.goods(X(490), X(628), (1.1, 1.8), (T, P, "wood", R), 8)
# The passage under a white curved board, with the doors of the flats at its back.
f.reveal(D, passage, -.3, 0)
x0, x1 = X(664), X(852)
bow = s.Polygon([(x0, Y(556)), *((x0 + (x1 - x0) * q, Y(548) + .22 * (1 - (2 * q - 1) ** 2)) for q in np.linspace(0, 1, 5)), (x1, Y(556)),
                 (x1, Y(525)), *((x0 + (x1 - x0) * q, Y(525) + .2 * (1 - (2 * q - 1) ** 2)) for q in np.linspace(1, 0, 5)), (x0, Y(525))])
f.relief(P, s.Polygon(bow.exterior.coords).buffer(0), 0, .2)
for a, b in ((X(668), X(712)), (X(788), X(846))):
    f.box(D if a < X(700) else T, a, b, .04, head - .05, -2.4, -2.3, (4,))
f.box(P, X(712), X(788), 2.45, 2.75, -2.42, -2.3, (4,))
for a, b in ((714, 749), (751, 786)):
    f.box("wood", X(a), X(b), .05, 2.4, -2.42, -2.32, (4,))
for a in (X(664), X(850)):
    f.box(C, a - .06, a + .06, .04, head - .05, -2.42, -.3, (0, 1, 4))
# Soho Printstore behind its shutter.
f.reveal(T, shut, -.1, 0)
h.flat(T, shut, -.1)
for k in range(1, 15):
    y = .15 + k * (Y(568) - .15) / 15
    h.flat(D, s.box(X(890), y - .012, X(1090), y + .012), -.09)
f.box(T, X(890), X(1100), Y(550), Y(520), 0, .1, (4,))
h.sign("SOHO PRINTSTORE", X(925), X(1072), Y(545), Y(525), .1, P, .16)
for a, b in ((858, 886), (1094, 1120)):
    f.box(T, X(a), X(b), 0, Y(530), 0, .14, (0, 4))
# The estate agent, pale.
f.reveal(C, door, -.15, 0)
h.flat("wood", door, -.15)
h.flat("glass", s.box(X(1147), 1.1, X(1179), Y(612)), -.13)
h.mwin(above, C, (), (), C, .05, .05, -.15)
h.mwin(agent, C, (.33, .67), (), C, .05, .05, -.15, glass="clear")
f.box(C, X(1198), X(1412), .85, .95, 0, .1, (4,))
f.box(C, X(1416), W, 0, Y(530), 0, .14, (0, 4))
for k in range(8):
    c = X(1222) + k * .45
    f.box(P, c - .16, c + .16, 1.15, 1.6, -.4, -.38, (0, 1, 3, 4, 5))
h.lights(X(1210), X(1400), 2.9, -1.1, 3, P)
for a, b in ((450, 482), (632, 660)):
    f.box(D, X(a), X(b), 0, Y(530), 0, .13, (0, 4))
    f.box(S, X(a), X(b), Y(530), Y(498), 0, .26, (4,))
h.save()
