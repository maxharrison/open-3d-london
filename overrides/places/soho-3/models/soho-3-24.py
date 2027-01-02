from big_r3 import *

B, C = "brick", "stone"
h = Big("24", BASE | EXTRA | {B: (0x8a7867, 0, .9), C: (0xc2bbb0, 0, .85), "iron": (0x282b2f, .3, .5), "panel": (0x5a628e, 0, .6),
                            "gold": (0xd19a2e, 0, .6), "red": (0xa84c36, 0, .6), "lamp": (0xffe2b0, 0, .4)})
h.keep = ("gold", "panel", "red")
h.cut(0, .6), h.cut(1, .7)
# Hopkins Street: three rows of openings, half window and half panel or brick.
f = h.use(0)
W, H = h.W, 13.8
starts = (.8, 3.3, 5.8, 8.5, 11.3, 14.1, 16.9, 19.8, 22.7, 25.8)
kind = "bpbPbpbPbp"                      # p: a panel at the right, P: at the left, b: brick at the right
rows = ((4.0, 6.25), (7.0, 9.3), (10.1, 12.5))
ops = [(box_(a, y0, a + 2, y1), k) for a, k in zip(starts, kind) for y0, y1 in rows]
slot = box_(31, 3.95, 32.4, 12.5)
big = [box_(35.6, y0, 39.6, y1) for y0, y1 in ((4.6, 7.3), (8.4, 11.1))]
g = box_(35.9, 0, 39.3, 3.6)
low = [(.9, 4.8), (5.6, 10.5), (11.2, 16.2), (17.0, 22.3)]
ent = box_(23.4, 0, 28.6, 3.1)
# One hole for the three floors of a column, with brick bands across it, takes fewer triangles than three.
cols = [box_(a, rows[0][0], a + 2, rows[2][1]) for a in starts]
h.face(B, DEEP, H, cols + [slot, *big, g, ent] + [box_(a, 0, b, 3.05) for a, b in low], back=.65)
for w in cols:
    f.reveal(B, w, -.35, 0)
    for y0, y1 in ((6.25, 7.0), (9.3, 10.1)):
        f.box(B, w.bounds[0], w.bounds[2], y0, y1, -.35, 0, (3, 4, 5))
for w, k in ops:
    x0, y0, x1, y1 = w.bounds
    m = x0 + 1.15 if k != "P" else x0 + .85
    a, b = (m, x1) if k == "P" else (x0, m)
    h.panes((a, y0, b, y1), "iron", 1, 1, -.35)
    c, d = (x0, m) if k == "P" else (m, x1)
    h.quad(B if k == "b" else "panel", c, d, y0, y1, -.2 if k == "b" else -.3)
    if k != "b":
        for q in (1.15,):
            h.f.relief(C, (o := s.Point((c + d) / 2, y0 + q).buffer(.42, quad_segs=2).simplify(.13)).difference(o.buffer(-.08)), -.285, -.285, "none")
f.reveal(B, slot, -.35, 0)
h.panes(slot, "iron", 1, 3, -.35)
for w in (*big, g):
    f.reveal(B, w, -.3, 0)
    h.panes(w, "iron", 2, 1, -.3)
for i, (a, b) in enumerate(low):
    hotel = i == 3
    h.shop(a, b, .0, 3.05, B, "iron", (3, 4, 5, 4)[i], -.25, ((7.2, 8.2) if i == 1 else None), .12 if hotel else .7, None if hotel else "red", deep=2.6,
           goods=0 if hotel else 3, shelves=(1.2,), names=("sash", "wood", "gold"))
    for e in (.3, .7):
        h.quad("lamp", a + (b - a) * e - .5, a + (b - a) * e + .5, 2.55, 2.62, -2.7)
f.box("iron", 5.6, 10.5, 2.55, 3.05, -.24, -.1)
h.sign("PANADERA", 6.8, 9.3, 2.66, 2.94, -.095, "sash", .17)
f.reveal(B, ent, -.35, 0)
h.quad("iron", 23.4, 28.6, 0, 3.1, -.35)
h.panes((24.8, 0, 27.2, 2.6), "iron", 2, [.08], -.33, .08)
h.quad("lamp", 24.8, 27.2, 2.72, 2.85, -.32)
f.box("iron", 16.5, 32.7, 3.45, 3.86, 0, 1.0)
f.box(C, 0, W, H, H + .06, -.6, .04)
# Berwick Street: a dark glazed end, then seven shops between brick piers.
f = h.use(1, 190, 2130, 503, .0209, .62)
X, Y, W = h.X, h.Y, h.W
T, g = 10.6, .62
e = X(365)
f1, f2 = (3.95, 6.37), (6.78, 9.2)
bays = [(425, 605), (655, 845), (890, 1085), (1130, 1330), (1372, 1577), (1622, 1825), (1875, 2085)]
# (left, right, panel side, colour): the panel takes .85 m of the opening
wins = [(468, 555, "r", "red"), (655, 697, 0, 0), (755, 840, "l", "red"), (890, 977, "r", "gold"), (1033, 1083, 0, 0), (1180, 1272, "l", "gold"),
        (1372, 1465, "r", "gold"), (1523, 1573, 0, 0), (1625, 1710, "l", "gold"), (1772, 1823, 0, 0), (1925, 2012, "r", "gold")]
holes = [box_(X(a), f1[0], X(b), f2[1]) for a, b, _, _ in wins]
h.face(B, DEEP, T, holes + [box_(X(a), g, X(b), 2.85) for a, b in bays], 0, e, back=.75)
for w in holes:
    f.reveal(B, w, -.2, 0)
for (a, b, side, col) in wins:
    for y0, y1 in (f1, f2):
        x0, x1 = X(a), X(b)
        m0, m1 = (x0, x1 - .8) if side == "r" else (x0 + .8, x1) if side == "l" else (x0, x1)
        h.panes((m0, y0, m1, y1), "iron", 1, 1, -.2)
        if side:
            p0, p1 = (m1, x1) if side == "r" else (x0, m0)
            h.quad(col, p0, p1, y0, y1, -.12)
    f.box(C, X(a), X(b), 6.37, 6.78, -.2, .02, (3, 4, 5))
names = (None, None, None, None, "WEAR", "BREADSTALL", "PIZZA")
doors = ((540, 575), (748, 780), (1052, 1083), (1212, 1250), (1452, 1492), None, None)
for (a, b), n, d in zip(bays, names, doors):
    x0, x1 = X(a), X(b)
    h.quad(C, x0, x1, 3.4, 3.86, .03)
    h.quad(C, x0, x1, 9.25, 9.62, .03)
    h.quad("iron", x0, x1, 2.85, 3.4, .03)
    h.shop(x0, x1, g, 2.85, B, "iron", 2 if d else 3, -.2, (X(d[0]), X(d[1])) if d else None, .4 if d else .8, None, goods=2, shelves=(1.3,), names=("sash", "red", "gold"))
    if n:
        tall = .36 if n in ("BREADSTALL", "PIZZA") else .22
        h.sign(n, x0 + .3, x1 - .3, 3.13 - tall / 2, 3.13 + tall / 2, .035, "sash", .2)
f.box(C, X(1165), X(1295), 2.97, 3.27, .03, .05)
h.sign("SELF SPACE", X(1175), X(1285), 3.02, 3.22, .055, "iron", .16)
piers = [e, *[X(q) for p in bays for q in p], W]
for a, b in zip(piers[::2], piers[1::2]):
    f.box(B, a, b, g - .3, 9.7, 0, .1, (0, 4))
f.box(B, e, W, 9.7, T, 0, .1)
f.box(C, e, W, T, T + .06, -.6, .13)
h.face("slate", DEEP, T - .5, [box_(.6, g, e - .15, 3.0)], -.25, 0, e, back=.5)
for r in (f1, f2):
    h.panes((.9, r[0], e - .7, r[1]), "iron", 2, 1, -.24)
h.shop(.6, e - .15, g, 2.85, "slate", "iron", 3, -.45, None, .4, None, out=-.25)
back = lambda a, b: h.band_of(a, b)
h.body(B, [(back(-1, 3), H), (back(3, 13), H), (back(3, 13), 16.8, "slate", H), (back(13, 17.8), H), (back(17.8, 60), T)])
h.save()
