from big_r6 import *

B, C, K, D, BL, DB = "brick", "stucco", "sash:black", "slate:dark", "sash:blue", "brick:dark"
Q = [(529686.44, 180866.07), (529686.99, 180867.81), (529686.83, 180869.22), (529686.15, 180871.28)]
h = Big("152", BASE | {B: (0x6c463d, 0, .9), C: (0xded9ca, 0, .8), K: (0x1d1f22, .1, .5), D: (0x383b3f, .2, .5), BL: (0x27486f, 0, .6), "lamp": (0xffb860, 0, .4), DB: (0x3b3736, 0, .9)},
        {"a": ("152a", "152a", 105, 1180), "b": ("152b", "152b", 235, 485), "c1": (Q[0], Q[1], 0, 1), "c2": (Q[1], Q[2], 0, 1), "c3": (Q[2], Q[3], 0, 1),
         "c": ("152c", "152c", 100, 2610)})
h.keep = ("lamp",)
T = 13.4
GL, TW, HT = 6.0, 14.9, 17.4        # Wardour Street: the end of the glass, the end of the dark tower, and its height
zones = [(h.zone("c", GL, TW, -1, 4.5), HT, DB, "slate"), (h.zone("c", -1, GL, -1, 4.5), T - .2, K, "slate")] + [(h.zone("b", -3, 13, -3, 1.6).union(h.zone("c2", -3.5, 4, -3, 1.6)), T - .2, K, "slate")]
rs = h.j["roofs"]
hs = [14.4, 10.6, 11.1, 13.3, 16.5, 19.0, 16.4]
for r, high in zip(rs, hs):
    zones.append((h.zone("a", -60, 80, r["from_front"] - 2 if r is rs[0] else r["from_front"], 80 if r is rs[-1] else r["to"]), high if r is not rs[0] else 13.2, B, "slate"))
h.mass(zones, [("b", .5, 8.9, 2.5, C, K), ("c", .1, GL, 2.5, C, K)])
plate = lambda name, a, b, c, e, d=0: h.f.relief(name, s.box(a, c, b, e), d, d, "none")


def wall(name, s0, s1, rows, h0, h1):
    """A wall with its openings in rows, from few triangles: rows is a list of (bottom, top, [(left, right)])."""
    y = h0
    for a, b, xs in rows:
        plate(name, s0, s1, y, a)
        x = s0
        for p, q in xs:
            plate(name, x, p, a, b)
            x = q
        plate(name, x, s1, a, b)
        y = b
    plate(name, s0, s1, y, h1)


# Winnett Street. The picture is a little too high.
f = h.use("a")
X, W = h.X, h.W
Y = lambda p: (800 - p) / 50 * .93
rows = [((125, 210), ((180, 75), (355, 250), (517, 415), (680, 580))), ((280, 363), ((98, 20), (265, 160), (437, 330), (600, 497), (735, 657))), ((427, 513), ((90, 5), (260, 152), (432, 325), (598, 493))),
        ((607, 690), ((150, 33), (325, 233), (500, 407), (673, 585), (775, 735))), ((757, 843), ((245, 130), (422, 308), (600, 512))), ((907, 998), ((238, 117), (415, 298), (570, 478), (692, 620))),
        ((1078, 1168), ((230, 108), (478, 372), (608, 515)))]
ws = [h.R(a + 9, b - 9, Y(p) + .1, Y(q) - .12) for (a, b), ys in rows for p, q in ys]
doors = [h.R(455, 512, 0, 2.3), h.R(757, 835, 0, 2.25), h.R(1073, 1140, 0, 2.3)]
slot = h.R(532, 556, 1.3, 2.3)
step = X(750)
columns = []        # the wall in upright strips, because the windows stand above each other
for w in sorted(ws + doors + [slot], key=lambda w: w.bounds[0]):
    if columns and w.bounds[0] < columns[-1][1]:
        columns[-1] = [columns[-1][0], max(columns[-1][1], w.bounds[2]), columns[-1][2] + [w]]
    else:
        columns.append([w.bounds[0], w.bounds[2], [w]])
x = 0
for a, b, holes in columns + [[W, W, []]]:
    if x < step < a:
        plate(B, x, step, DEEP, 15.0)
        x = step
    top = 15.0 if x < step else T
    plate(B, x, a, DEEP, top)
    y = DEEP
    for w in sorted(holes, key=lambda w: w.bounds[1]):
        x0, y0, x1, y1 = w.bounds
        plate(B, a, b, y, y0)
        for p, q in ((a, x0), (x1, b)):
            if q - p > .005:
                plate(B, p, q, y0, y1)
        y = y1
    if holes:
        plate(B, a, b, y, top)
    x = b
for a, b, top in ((0, step, 15.0), (step, W, T)):
    f.relief(B, s.box(a, DEEP, b, top), -.45, 0, "all", False)
for w in ws:
    h.pane(w, C, 2, 2 if w.bounds[3] - w.bounds[1] > 1.5 else 1, -.3, .09, sill=None, split=.62 if w.bounds[3] - w.bounds[1] > 1.5 else None)
    x0, y0, x1, y1 = w.bounds
    f.sweep(C, [(0, y0 - .12), (.09, y0)], x0 - .14, x1 + .14, False)
    for q in ((x0 - .14, x0, y0, y1 + .14), (x1, x1 + .14, y0, y1 + .14), (x0, x1, y1, y1 + .14)):
        plate(C, *q, .04)
f.box(B, 0, step, 12.5, 15.0, -3, -.44, (0,))
f.box(C, 0, step, 14.9, 15.12, -3, .1)
f.box(C, step, W, T - .1, T + .15, -.45, .1)
for d, (a, b, c, e) in zip(doors, ((440, 567, 410, 577), (748, 857, 733, 885), (1062, 1176, 1048, 1180))):
    hs2 = [d, slot] if a == 440 else [d]
    f.relief(C, s.box(X(a), 0, min(X(b), W), 3.0).difference(s.union_all(hs2)), 0, .06)
    f.sweep(C, [(0, 3.0), (.05, 3.1), (.13, 3.22), (.15, 3.35), (0, 3.35)], X(c), min(X(e), W))
    h.leaves(d, C, K, 2 if b - a < 115 and a == 748 else 1, -.45, None)
h.pane(slot, C, 1, 1, -.1, glass="lamp", sill=None)
f.box(BL, X(434), X(562), 2.42, 2.92, .06, .1, (4,))
h.sign("SONDHEIM", X(438), X(556), 2.68, 2.88, .1, "sash", .15)
h.sign("STAGE DOOR", X(438), X(556), 2.45, 2.65, .1, "sash", .15)
f.box(C, X(985), X(1055), 0, 1.95, 0, .05, (4,))
for k in range(7):
    f.box("iron", X(992), X(1048), .2 + k * .23, .27 + k * .23, .05, .07, (0, 1, 3, 4, 5))
for p in (397, 877):
    f.box(K, X(p), X(p) + .13, 0, T, 0, .15, (0, 1, 4))
for p in (237, 558, 732, 1045):
    f.box("lamp", X(p) - .09, X(p) + .09, 4.15, 4.5, .08, .25, (1, 4))
    f.box(K, X(p) - .12, X(p) + .12, 4.5, 4.58, .03, .28, (1, 3, 4, 5))
# Shaftesbury Avenue: dark glass round the corner.
for n in ("b", "c1", "c2", "c3"):
    f = h.use(n)
    W, flat = h.W, n == "b"
    # The adverts hide the other bands of glass.
    bands = [s.box(.3 if flat else .08, a, W - (.2 if flat else .08), b) for a, b in ((3.7, 4.5), (8.0, 9.5), (10.7, 12.3)) if flat or a != 8]
    low = s.box(.4 if flat else .1, .1, W - .3 if flat else W - .1, 2.5)
    wall(K, 0, W, [(w.bounds[1], w.bounds[3], [(w.bounds[0], w.bounds[2])]) for w in [low] + bands], DEEP, T)
    for w in bands:
        h.pane(w, K, 6 if flat else 1, 1, -.15, .05, .1, sash=D, sill=None)
    for k in range(7 if flat else 1):
        q = .2 + k * (W - .4) / 6 if flat else 0
        f.box(D, q, q + .1, 4.8, 12.4, 0, .08, (4,))
    for y in (7.5, 9.85):
        f.box(D, 0, W, y, y + .12, 0, .08, (4,))
    if flat:
        h.shopwin(low, K, 7, D)
        f.box(D, low.bounds[0], low.bounds[2], 2.0, 2.1, -.16, -.08)
    else:
        h.pane(low, K, 1, 1, -.2, .07, sash=D, sill=None)
f = h.use("b")
W = h.W
# Adverts stay plain boards in their main colour.
f.box(BL, .3, W - .2, 9.55, 10.6, .1, .2, (4,))
f.box(BL, .2, W - .1, 4.75, 5.15, .1, .25, (4,))
f.box(D, .5, W - .5, 5.2, 7.6, .1, .18, (4,))
corner = h.zone("c2", -4, 5, -5, 3).union(h.zone("c", -2, GL, -3, 1)).difference(h.zone("b", -20, 9.3, -9, 20))
h.ring(BL, .15, 4.75, 10.6, corner.intersection(h.plan.buffer(1)))
all_ = corner.union(h.zone("b", 0, 9.31, -5, .3))
h.ring(K, 1.3, 2.55, 3.45, all_.union(h.zone("c", 0, TW, -3, 1)), D)
h.ring(K, 1.2, T - .15, T + .15, all_, D)
for k in range(5):
    q = .5 + k * (W - 1) / 5
    f.box(BL if k % 2 else D, q, q + 1.4, 2.7, 3.3, 1.35, 1.46, (0, 1, 3, 4, 5))
f.railing("sash", .1, W, T + .15, T + .75, 1.0, .9)
f.box(B, 3.2, 6.2, .04, 1.0, -1.9, -1.45, (0, 4))
f.box(C, 3.15, 6.25, 1.0, 1.07, -1.95, -1.4, (0, 4))
h.lights(.8, 8.6, 2.3, -1, 4)
h.blade(BL, .35, 6.1, 9.4, .3, 2.1, [], .5)

# Wardour Street. The street falls to the left, so the doors there begin lower.
f = h.use("c")
W = h.W
foot = lambda x: -.6 * (1 - x / W)


def front(name, a, b, c, e, d, skip=(0, 1, 3, 4, 5)):
    Wall.box(f, name, a, b, c, e, 0, d, skip)


# The glass beside the corner, with the same bands.
bands = [(.1, 2.5), (3.7, 4.5), (10.7, 12.3)]
wall(K, 0, GL, [(a, b, [(.1, GL - .15)]) for a, b in bands], DEEP, T)
for a, b in bands[1:]:
    h.pane(s.box(.1, a, GL - .15, b), K, 4, 1, -.15, .05, .1, sash=D, sill=None)
h.shopwin(s.box(.1, .1, GL - .15, 2.5), K, 4, D)
# The dark tower.
small = [(8.6, 9.5)]
f.box(DB, GL, TW, 12.5, HT, -.45, 0, (0, 1, 2, 4))
wall(DB, GL, TW, [(3.5, 4.0, [(10.8, 12.3)]), (5.9, 6.95, small), (9.0, 10.05, small), (12.15, 13.25, small)], DEEP, HT + .1)
for y, e in ((5.9, 6.95), (9.0, 10.05), (12.15, 13.25)):
    h.pane(s.box(8.6, y, 9.5, e), DB, 1, 1, -.25, .06, sash=C, sill=None)
h.pane(s.box(10.8, 3.5, 12.3, 4.0), DB, 1, 1, -.25, .06, sash=K, sill=None)
f.box(K, GL, TW + .9, HT, HT + .5, -.5, 1.0, ())
for k in range(5):      # the coloured glass and the blue boards on the canopy
    front("lamp" if k in (0, 2, 4) else BL, *((1.0, 1.9), (2.2, 4.6), (4.9, 7.6), (7.9, 12.5), (12.7, 14.2))[k], 2.68, 3.32, 1.46)
for a, b, n in ((7.3, 8.5, 1), (10.7, 12.3, 2)):
    y = foot(a)
    plate(C, a - .09, b + .09, y, 2.15, .02)
    plate(K, a, b, y, 2.05, .04)
    if n == 1:
        plate("glass", a + .2, b - .2, .6, 1.8, .06)
    else:
        plate(D, (a + b) / 2 - .02, (a + b) / 2 + .02, y, 2.05, .06)
for a, b in ((6.1, 7.05), (8.95, 10.4), (12.9, 14.5)):          # posters, as plain boards
    front(D, a - .06, b + .06, .15, 2.1, .06)
    plate(BL, a, b, .22, 2.03, .08)
# The long brick side: eleven bays of 3.2 m between pilasters.
n = 11
p = (W - TW) / n
cs = [TW + (k + .5) * p + .12 for k in range(n)]
wins = [(c - .62, c + .62) for c in cs]
gate = cs[9] - .2
P0, P1 = 13.0, 13.75
f.box(B, TW, W, 10, P0, -.45, -.4, (0, 1, 2, 3, 5))
wall(B, TW, W, [(5.6, 7.75, wins), (9.35, 11.5, wins)], DEEP, P0)
for y, e in ((5.6, 7.75), (9.35, 11.5)):
    plate("sash", TW, W, y, e, -.3)      # the frames and the heads run behind the wall from end to end
    f.box(C, TW, W, e, e + .02, -.3, 0, (1, 2, 3, 4, 5))
    for a, b in wins:
        f.box(C, a - .02, a, y, e, -.3, 0, (0, 1, 2, 4, 5))
        f.box(C, b, b + .02, y, e, -.3, 0, (0, 1, 2, 3, 4))
        plate("glass", a + .12, (a + b) / 2 - .04, y + .08, y + 1.28, -.28)
        plate("glass", (a + b) / 2 + .04, b - .12, y + .08, y + 1.28, -.28)
        plate("glass", a + .12, b - .12, y + 1.4, e - .12, -.28)
        for q in ((a - .16, a, y, e + .16), (b, b + .16, y, e + .16), (a, b, e, e + .16))[:3 if y > 9 else 2]:
            plate(C, *q, .04)
for k in range(n + 1):
    a = TW + k * p - .33
    a, b = max(a, TW), min(a + .66, W)
    front(B, a, b, 3.45, P1, .1, (0, 1, 4))
    f.box(D, a - .03, b + .03, P1, P1 + .1, -.1, .14, (0, 3, 2, 5))
    for y, e, d in ((8.0, 8.32, .12),):
        plate(C, a - .03, b + .03, y, e, d)
for y, e, d in ((3.45, 3.7, .13), (5.35, 5.5, .13), (9.1, 9.25, .13), (11.95, 12.15, .14)):
    front(C, TW, W, y, e, d, (3, 4, 5))
plate(C, TW, W, 8.0, 8.3, .03)
for a, b in wins:
    plate(C, a - .3, b + .3, 7.75, 8.0, .03)
f.sweep(C, [(.105, 4.4), (.115, 4.6), (.14, 4.8), (.14, 4.95), (0, 5.0)], TW, W, False)
f.box(D, TW, W, P0, P0 + .1, -.45, .06, (0, 3, 5))


def hood(c, half, y=2.5):
    """A shelf on a white frame, with a flared block above it."""
    front(C, c - half - .25, c + half + .25, y, y + .22, .15, (4,))
    f.relief(C, s.Polygon([(c - half - .1, y + .22), (c + half + .1, y + .22), (c + half - .2, y + .85), (c - half + .2, y + .85)]), .07, .07, "none")
    plate(C, c - half + .1, c + half - .1, y + .85, y + .98, .12)


def door(c, half, leaves=2):
    y = foot(c)
    plate(C, c - half - .2, c + half + .2, y, 2.5, .04)
    plate(K, c - half, c + half, y, 2.05, .06)
    if leaves > 1:
        plate(B, c - .015, c + .015, y, 2.05, .08)


for k in (0, 3, 4):
    door(cs[k], .78)
    hood(cs[k], .9)
for k in (1, 2):
    c, y = cs[k], .8
    plate(C, c - .62, c + .62, y - .12, 2.5, .04)
    plate("glass", c - .42, c - .03, y + .05, 1.95, .06)
    plate("glass", c + .03, c + .42, y + .05, 1.95, .06)
    hood(c, .6)
# A wide white frame with a small door, a large door and a vent.
c = cs[6] - .4
y = foot(c)
plate(C, c - 1.65, c + 1.65, y, 2.5, .04)
plate(K, c - 1.45, c - .9, y, 2.05, .06)
plate(K, c - .5, c + .65, y, 2.05, .06)
for k in range(5):
    plate(D, c + .85, c + 1.5, .75 + k * .27, .87 + k * .27, .06)
front(C, c - 1.75, c + 1.75, 2.5, 2.7, .15, (4,))
hood(c, .75, 2.5)
# The white board, without its pictures, and the gate under its flat arch.
front(C, cs[7] - .9, cs[8] + 1.0, .55, 3.35, .07, (0, 4))
plate("sash", cs[7] - .82, cs[8] + .92, .63, 3.27, .09)
arch = lambda half, y, r: s.Polygon([(gate - half, foot(gate)), (gate + half, foot(gate)), *[(gate + half * q, y + r * (1 - q * q)) for q in (1, .6, .2, -.2, -.6, -1)]])
f.relief(C, arch(1.6, 2.5, .55), .05, .05, "none")
f.relief(K, arch(1.42, 2.4, .48), .08, .08, "none")
plate(C, gate - .16, gate + .16, 2.85, 3.45, .12)
door(cs[10], .5)
hood(cs[10], .6)
for x in (TW + 7 * p - .1, TW + 10 * p - .1):
    front(K, x, x + .12, 0, 11.9, .15, (0, 1, 4))
for c in (TW + .37, cs[1] - 1.1, cs[2] - 1.15, cs[5] - .9):      # posters, as plain boards
    plate(BL, c - .3, c + .3, .31, 1.89, .05)
front(BL, W - .6, W - .35, 6.1, 11.0, 1.1, (4,))
h.use("c1")


def sign(word, x0, x1, h0, h1, d, name="sash", thick=.15):
    shape = letters.text(word, x0, x1, h0, h1, thick)
    h.f.relief(name, shape.simplify((h1 - h0) * .14), d + .015, d + .015, "none")


h.sign = sign
h.blade(K, .9, 6.3, 9.0, .3, .95, [("SONDHEIM", .5, "sash", .3)], .22)
h.save()
