from big_r2 import *

Block.keep = ("in", "green")

B, S, R1, K = "brick", "stone", "stucco:red", "iron"
h = Big("79", {B: (0x86483a, 0, .9), S: (0x9b8a77, 0, .85), R1: (0x7d1f22, 0, .5), K: (0x26282a, .2, .5), "slate": (0x55585d, .1, .7), "green": (0x4c6b3a, 0, .7),
               "gold": (0xc2a04e, .2, .5), "lamp": (0xffb050, 0, .4), "wood": (0x5b3524, 0, .7), "in": (0xc39a6c, 0, .8)}, 11.5, [0])
f, W = h.use(0).f, h.W
H = 11.5
f1, f2, f3 = (4.95, 6.6), (8.0, 9.6), (11.75, 13.0)
A, Z = (.5, 4.45), (7.95, W - .2)
xs = [(1.15, 2.05), (2.6, 3.5), (5.55, 6.3), (8.65, 9.55), (10.1, 11.0)]
ws = [R(a, lo, b, hi) for a, b in xs for lo, hi in (f1, f2)]
bays = [R(.3, .75, 3.9, 3.35), R(7.6, .75, 9.2, 3.35), R(9.3, .75, 11.5, 3.35)]
bays = [R(.3, .75, 3.9, 3.35), R(4.3, .75, 5.1, 3.35), R(6.15, .75, 6.9, 3.35), R(9.35, .75, 11.5, 3.35)]
doors = [R(5.15, .05, 6.1, 3.35), R(7.5, .05, 9.15, 3.35)]
h.face(R1, DEEP, 3.7, bays + doors)
h.face(B, 3.7, H, ws)
for w in ws:
    x0, lo, x1, hi = w.bounds
    h.pane(w, S, 2, 1, -.2, rim=True)
    h.flat("sash", x0, x1, lo + (hi - lo) * .68, lo + (hi - lo) * .68 + .07, -.17)
    f.relief(S, w.buffer(.16, join_style="mitre").difference(w).intersection(R(0, lo, 99, 99)), .07, .07, "none")
# stone piers, bands and the cornice
for c in (.25, 4.6, 7.8, W - .2):
    f.box(S, c - .2, c + .2, 4.4, 10, 0, .11, (4,))
for a, b in (A, Z):
    f.box(S, (a + b) / 2 - .13, (a + b) / 2 + .13, 4.8, 9.9, 0, .1, (4,))
f.box(S, 0, W, 6.8, 7.5, 0, .09, (4,))
f.box(S, 0, W, 7.5, 7.68, 0, .22, (4,))
f.box(S, 0, W, 9.85, 10.05, 0, .14, (4,))
f.box(S, 0, W, 10.1, 10.75, 0, .08, (4,))
f.cornice(S, 0, W, 10.8, 11.5, .5)
for x0, x1 in ((1.0, 1.7), (2.9, 3.7), (5.3, 6.6), (8.5, 9.6), (10.0, 11.1)):
    f.box(B, x0, x1, 6.95, 7.35, .08, .1, (4,))
f.gable(S, 8.5, 11.2, 6.85, .5, .05, .2, True)
for a, b in ((.9, 3.8), (5.3, 6.55), (8.3, 11.3)):        # iron balconies
    f.box(K, a, b, 7.62, 7.72, 0, .45, (4,))
    h.rail(K, a, b, 7.7, .43, .3, .55)
# the two gables
for a, b in (A, Z):
    c = (a + b) / 2
    holes = [R(x, *[v for v in (f3[0],)], x + .8, f3[1]) for x in (c - 1.2, c + .35)]
    f.relief(B, R(a, 11.5, b, 13.5).difference(s.union_all(holes)), -2.5, 0, "all")
    for w in holes:
        h.pane(w, S, 2, 2, -.18, rim=True)
        f.relief(S, w.buffer(.14, join_style="mitre").difference(w), .06, .06, "none")
    for q in (a + .15, c - .05, b - .15):
        f.box(S, q - .17, q + .17, 11.5, 13.4, 0, .1, (4,))
    f.box(S, a - .1, b + .1, 13.35, 13.65, -2.5, .25)
    f.gable(S, a + .4, b - .4, 13.65, .75, -.5, .1, True)
f.box(S, 4.45, 7.95, 11.5, 11.75, -.3, .05)
p = [f.at(4.45, 11.5, -.35), f.at(7.95, 11.5, -.35), f.at(7.95, 13.2, -1.9), f.at(4.45, 13.2, -1.9)]
t = [[p[0], p[1], p[2]], [p[0], p[2], p[3]]]
f.m.add("slate", t if not f.flip else [v[::-1] for v in t])
f.box("slate", 5.4, 6.8, 11.75, 12.85, -1.8, -.5, (0, 4))
h.pane(R(5.6, 11.9, 6.6, 12.65), None, 2, 1, -.48, rim=True)
for a, b in ((4.0, 4.9), (7.3, 8.5)):
    f.box(B, a, b, 11.5, 15.0, -2.6, -1.2, (0,))
    f.box(S, a - .07, b + .07, 15.0, 15.2, -2.67, -1.13)
    for k in range(3):
        f.lathe(B, a + (k + .5) * (b - a) / 3, -1.9, [(.13, 15.2), (.1, 15.7)], 5)
# the turret
c, d = -.63, -.77
f.lathe(S, c, d, [(.85, 4.4), (.85, 6.0), (1.1, 6.7), (1.1, 7.5), (1.25, 7.6), (1.25, 7.72), (1.05, 10), (1.3, 10.9), (1.35, 11.4), (1.0, 11.45), (1.0, 13.3), (1.35, 13.5), (1.3, 13.75)], 10)
f.lathe("slate", c, d, [(1.3, 13.75), (1.1, 14.4), (.5, 14.9), (.35, 15.5), (.02, 16.2)], 8)
for x, e in ((.0, 1.0),):
    for lo, hi, r in ((4.9, 6.0, .87), (8.0, 9.6, 1.06), (11.7, 13.0, 1.01)):
        ang = np.radians([118, 142])
        for turn in (0, 46):
            u = [(c + r * np.cos(v), d + r * np.sin(v)) for v in np.radians((78 - turn - 13 + 46, 78 - turn + 13 + 46))]
            q = [f.at(u[0][0], lo, u[0][1]), f.at(u[1][0], lo, u[1][1]), f.at(u[1][0], hi, u[1][1]), f.at(u[0][0], hi, u[0][1])]
            g = Front(f.m, *[(f.a + f.along * t + f.out * e) for t, e in u], inside=f.a + f.along * c + f.out * d)
            h.f = g
            h.pane(R(0, lo, g.length, hi), None, 2, 1, .03, rim=True)
            h.f = f
# the red pub front
f.box(R1, 0, W, 3.6, 3.75, 0, .14, (4,))
f.box("gold", .1, W - .1, 3.75, 4.4, 0, .12, (4,))
f.box(R1, .3, W - .3, 3.83, 4.32, .12, .14, (4,))
f.box(R1, 0, W, 4.4, 4.58, 0, .26, (4,))
f.box("green", .1, W - .1, 4.58, 4.76, 0, .24, (4,))
for k in range(6):
    f.bump("green", .9 + k * 2.0, 4.76, .4, .1, .15, 4)
h.room(.3, W - .45, 3.35)
for a, b in ((0, .3), (3.9, 4.3), (6.9, 7.5), (11.5, W)):
    f.box(R1, a, b, .55, 3.6, 0, .09, (4,))
    f.box(S, a, b, 0, .55, 0, .14, (4,))
    f.box("gold", a, b, 3.2, 3.3, .09, .12, (4,))
for w in bays:
    a, lo, b, hi = w.bounds
    n = max(1, round((b - a) / 1.1))
    h.pane(w, R1, n, 1, -.2, R1, glass="clear", t=.1, rim=True)
    h.flat(R1, a, b, 2.3, 2.4, -.16)
    f.box(R1, a + .1, b - .1, .2, .6, 0, .05, (4,))
    for k in range(n):
        m = a + (k + .5) * (b - a) / n
        o = s.Point(m, 2.85).buffer(.3, quad_segs=2)
        f.relief(R1, o.difference(s.Point(m, 2.85).buffer(.2, quad_segs=2)), -.17, -.17, "none")
for w in doors:
    a, _, b, _ = w.bounds
    n = 1 if b - a < 1.2 else 2
    h.pane(w, R1, n, 1, -.3, R1, glass="clear", t=.12, rim=True)
    f.box(R1, a, b, .05, .9, -.32, -.24, (0, 4))
    f.box(R1, a, b, 2.3, 2.45, -.32, -.22, (4,))
h.flat("green", 5.35, 5.9, 1.0, 1.9, -.27)
h.counter(2, 9.5, "wood", "wood", -2.2)
h.goods(1.2, 10.4, (1.5, 2.0), ("gold", "green", "lamp", "sash"), 10)
h.lights(.8, 11, 2.7, -.9, 5)
# the board on the cut corner
up = 0
e = h.extra((529585.17, 180752.44), (529584.39, 180751.63))
L = e.length
e.box(R1, 0, L, 3.6, 4.5, -.1, .14, (4,))
e.box("green", 0, L, 3.78, 4.32, .1, .15, (4,))
h.flat(R1, 0, L, -.3, 3.6, .01)
h.pane(R(.2, .9, L - .2, 3.2), None, 1, 2, .03, R1, rim=True)
g = h.extra((529585.14, 180753.63), (529585.17, 180752.44))
L = g.length
g.box(R1, 0, L, 3.6, 4.5, -.1, .14, (4,))
g.box("green", 0, L, 3.76, 4.34, .1, .15, (4,))
h.word("TAVERN", L / 2, 3.93, .22, .15, "gold", L * .95)
h.flat(R1, 0, L, -.3, 3.6, .01)
h.pane(R(.15, .9, L - .15, 3.2), None, 1, 2, .03, R1, rim=True)
h.mass(3.6, [(h.zone(0, 4.45, 7.95, 9, -1.9), 11.5, B, "slate"), (None, 13.3, B, "slate")], B)
h.save()
