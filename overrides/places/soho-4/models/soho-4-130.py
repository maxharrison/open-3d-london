from extra_r6 import *

B, R, K, C, G, D = "brick", "brick:red", "brick:dark", "stucco", "sash:green", "iron"
h = Big("130", BASE | {B: (0x5e403a, 0, .9), R: (0x86493a, 0, .9), C: (0xcdc6b6, 0, .8), "sash": (0xe9e7e0, 0, .6), G: (0x4c6462, 0, .6),
                       K: (0x4a2f2a, 0, .9), "in": (0xa87a4c, 0, .8), "wood": (0x6a4226, 0, .7), "green": (0x3e5a30, 0, .9), "lamp": (0xffc870, 0, .4)}, [(180, 1272, 900, .0225)], 16.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, 16.0
head = Y(684)
h.keep = ("in", "sash")
h.mass(B, head, [(-1, 3, H - .3), (3, 60, 19.4)], floor="wood")
# Two floors with three tall arches.
mids, r, sill, spring, top = (5.95, 10.3, 14.65), 1.55, Y(632), Y(462), Y(378)
arches = [ell(c, r, sill, spring, top, 10) for c in mids]
sides = [h.rect(a, b, *q) for a, b in ((220, 304), (1108, 1212)) for q in ((345, 440), (535, 660))]
h.face(B, head, H, arches + sides)
for w in sides:
    h.mwin(w, B, (.5,), (.5,), "sash", .05, .07, -.15, (4, 4))
    f.box(C, w.bounds[0] - .08, w.bounds[2] + .08, w.bounds[1] - .12, w.bounds[1], -.05, .1, (0, 4))
for c, w in zip(mids, arches):
    h.mwin(w, R, (.27, .73), (), G, .2, .1, -.24, (6, 9), G)
    f.box(G, c - r, c + r, Y(492), spring, -.24, -.12, (4,))
    f.box(G, c - r, c + r, Y(576), Y(566), -.24, -.14, (4,))
    f.relief(R, ell(c, r + .6, spring, spring, top + .6, 10).difference(ell(c, r, spring - 1, spring, top, 10)), 0, .1)
    t = np.linspace(.12, np.pi - .12, 13)
    for a in t:
        e = lambda k, q: (c + (r + k) * np.cos(a + q), spring + (top - spring + k) * np.sin(a + q))
        h.flat(K, s.Polygon([e(.2, -.045), e(.38, -.04), e(.38, .04), e(.2, .045)]), .11)
    f.box(R, c - .22, c + .22, top + .05, top + 1.25, 0, .24, (4,))
    f.box(D, c - r + .1, c + r - .1, sill - .1, sill + .25, .02, .3)
    for k in range(5):
        f.bump("green", c - 1.2 + .6 * k, sill + .3, .42, .1, .32, 4)
for a, b in ((mids[0] - r - .95, mids[0] - r), (mids[0] + r, mids[1] - r), (mids[1] + r, mids[2] - r), (mids[2] + r, mids[2] + r + .95)):
    f.box(R, a + .05, b - .05, head, spring - .5, 0, .12, (0, 1, 4))
    f.cornice(R, a - .05, b + .05, spring - .5, spring + .1, .3)
# The wide white cornice with its beams.
f.sweep("sash", [(0, 14.35), (.1, 14.75), (.8, 14.85), (.8, 15.15), (.93, 15.3), (.93, 15.8), (0, 16.02)], 0, W)
for a in (335, 560, 795, 1048):
    f.box(C, X(a) - .14, X(a) + .14, 14.3, 14.86, 0, .76, (1, 4))
f.row(C, 0, W, .9, .1, 14.7, 14.87, 0, .7)
f.box("slate", 0, W, H, H + .05, -.6, .1)
# Ground floor: pale ends and a dark shop in the middle.
L, M = X(395), X(1005)
w1, door, w2 = s.box(X(408), .6, X(528), 3.3), s.box(X(628), .05, X(745), 3.3), s.box(X(850), .6, X(985), 3.3)
flats, light = s.box(X(1118), .05, X(1195), 3.1), s.box(X(1086), .05, X(1114), 3.1)
h.face(C, DEEP, head, [], s1=L)
h.face(D, DEEP, head, [w1, door, w2], s0=L, s1=M)
h.face(C, DEEP, head, [flats, light], s0=M)
h.mwin(w1, D, (.5,), (.75,), D, .07, .05, -.16, glass="clear")
h.mwin(w2, D, (.33, .67), (.75,), D, .07, .05, -.16, glass="clear")
f.reveal(D, door, -.3, 0)
h.door(s.box(X(628), .05, (X(628) + X(745)) / 2, 2.5), D, D, 0, -.25, True, D)
h.door(s.box((X(628) + X(745)) / 2, .05, X(745), 2.5), D, D, 0, -.25, True, D)
h.flat("clear", s.box(X(628), 2.5, X(745), 3.3), -.25)
h.door(flats, C, G, 0, -.2, frame=G)
h.mwin(light, C, (), (), G, .05, .05, glass="glass")
for a, b in ((345, 386), (1030, 1062)):
    f.box(G if a < 400 else C, X(a), X(b), 0, head, 0, .1, (0, 1, 4))
for a, b in ((180, 340), (1200, 1272)):
    f.box(D, X(a), X(b), 0, 1.25, 0, .04, (0, 4))
f.box(C, 0, X(345), Y(690), Y(676), 0, .18, (4,))
f.box(C, X(1062), W, Y(690), Y(676), 0, .18, (4,))
for a in (575, 800):
    f.box("lamp", X(a) - .12, X(a) + .12, 2.55, 2.65, .02, .2)
h.awning(D, X(200), X(1250), Y(692), 3.75, 1.05, .4)
h.counter(X(640), X(900), C, "wood")
h.goods(X(410), X(980), (1.6, 2.2), ("sash", "lamp", "wood", "green"), 11)
h.lights(X(410), X(985), 2.7, -1.1, 7)
for a in (440, 500, 870, 940):
    h.cafe(X(a), -.95)
h.save()
