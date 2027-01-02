from big_r2 import *

Block.keep = ("in",)

B, Y, G, K = "brick", "brick:yellow", "stucco", "iron"
h = Big("71", {B: (0x744334, 0, .9), Y: (0x8f7546, 0, .9), G: (0xb5b2a9, 0, .8), K: (0x1d1f22, .2, .5), "sash": (0x2d3a40, .2, .5),
               "stone": (0xbdb8ab, 0, .8), "slate": (0x53575c, .1, .7), "lamp": (0xffb05a, 0, .4), "wood": (0x7a5032, 0, .7), "white": (0xe6e4de, 0, .6),
               "in": (0xd2b184, 0, .8)}, 14.7, [0, 1])
H = 14.7
f, W = h.use(0).f, h.W
rows = [(5.1, 7.5), (8.2, 10.3), (11.1, 13.1)]
A, Z = 6.4, 21.8


def smalls(k):
    return ((7.3, 7.9), (8.3, 8.9), (9.4, 10.7)) if k % 2 == 0 else ((7.3, 9.0), (9.4, 9.9), (10.2, 10.7))


left = [R(a, lo, b, hi) for a, b in ((.9, 4.1), (5.0, 5.55)) for lo, hi in rows]
right = [R(a, lo, b, hi) for a, b in ((22.9, 27.4), (29.2, 33.4)) for lo, hi in rows]
grey = [R(a, lo, b, hi) for k, (lo, hi) in enumerate(rows) for a, b in smalls(k)]
talls = [R(11.5, 5.1, 15.9, 13.6), R(17.0, 5.1, 20.6, 13.6)]
d1, d2, d3 = R(.5, .05, 5.4, 3.3), R(23.7, .05, 28.3, 3.3), R(30.0, .05, 33.9, 3.3)
h.face(B, DEEP, H - .35, left + [d1], 0, 0, A)
h.face(G, 3.9, H - .35, grey + talls, 0, A, Z)
h.face(B, DEEP, H - .35, right + [d2, d3], 0, Z, W)
f.box("slate", 0, W, H - .35, H, -.5, .06)
for w in left + right:
    wide = w.bounds[2] - w.bounds[0] > 1
    h.pane(w, B, 4 if wide else 1, 2, -.38, sill="stone")
for w in grey:
    h.pane(w, G, 1 if w.bounds[2] - w.bounds[0] < 1 else 2, 3, -.38)
for w in talls:
    x0, y0, x1, y1 = w.bounds
    h.pane(w, G, 6, 1, -.38)
    for lo in (5.9, 6.7, 9.0, 9.7, 12.0, 12.7):
        h.flat("sash", x0, x1, lo, lo + .05, -.355)
    for lo in (7.55, 10.45):
        f.box(K, x0, x1, lo, lo + .55, -.39, -.1, (4,))
        f.box(K, x0, x1, lo + .5, lo + .58, -.39, .05, (4,))
    f.box(G, x0 - .25, x1 + .25, 4.85, 5.1, -.05, .25, (0, 4))
h.flat("slate", 16.43, 16.47, 3.9, H - .4, .01)
h.flat("slate", 11.1, 11.13, 3.9, H - .4, .01)
for a, b in ((0, .5), (5.4, A), (Z, 23.7), (28.3, 30.0), (33.9, W)):
    h.flat(K, a, b, -.3, .85, .015)
    f.box("stone", a, b, .85, 1.0, 0, .05, (4,))
    c = (a + b) / 2
    f.box("lamp", c - .12, c + .12, 2.0, 2.3, 0, .1, (4,))
for w, n in ((d1, 4), (d2, 3), (d3, 3)):
    h.pane(w, B, n, 1, -.35, K, glass="slate", t=.12, rim=True)
    x0, _, x1, _ = w.bounds
    f.box(K, x0 - .12, x1 + .12, 3.3, 3.45, 0, .06, (4,))
    h.flat(K, x0, x1, 2.4, 2.55, -.31)
h.pane(R(31.4, .15, 32.5, 2.4), None, 1, 1, -.3, K, glass="glass")
h.pane(R(25.2, .15, 26.8, 2.4), None, 2, 1, -.3, K, glass="glass")
# under the grey part: two glazed shops, and the way to the yard between them
h.low.append(h.zone(0, A, Z, 1, -5.02))
f.box(G, A, Z, 3.88, 3.92, -5, 0, (1, 2, 3, 4, 5))
f.box("slate", A, Z, -.05, .02, -5, .1, (0, 2, 3, 4, 5))
h.flat("in", A, Z, 0, 3.9, -4.98)
for c, r in ((11.3, .28), (16.9, .28)):
    f.lathe(G, c, -.4, [(r, 0), (r, 3.9)], 8)
h.flat(K, 11.9, 16.3, 0, 3.9, -4.95)
for a, b, turn in ((A, 11.6, 1), (16.6, Z, -1)):
    pts = [(a, -1.0), (b - 1.2, -1.0), (b, -2.6), (b, -5)] if turn > 0 else [(b, -1.0), (a + 1.2, -1.0), (a, -2.6), (a, -5)]
    for (x0, e0), (x1, e1) in zip(pts, pts[1:]):
        for lo, hi, name in ((0, .45, K), (.45, 3.2, "clear"), (3.2, 3.9, K)):
            q = [f.at(x0, lo, e0), f.at(x1, lo, e1), f.at(x1, hi, e1), f.at(x0, hi, e0)]
            tri = [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
            f.m.add(name, tri if (turn > 0) != f.flip else [v[::-1] for v in tri])
        n = max(1, round(np.hypot(x1 - x0, e1 - e0) / 1.3))
        for k in range(n + 1):
            x, e = x0 + (x1 - x0) * k / n, e0 + (e1 - e0) * k / n
            f.box(K, x - .05, x + .05, .45, 3.2, e - .05, e + .05, (0, 1, 4))
    lo, hi = (a + .4, b - .8) if turn > 0 else (a + .8, b - .4)
    for y in (.9, 1.5, 2.1):
        f.box("wood", lo, hi, y, y + .05, -2.9, -2.4, (4,))
        for k in range(5):
            x = lo + (k + .5) * (hi - lo) / 5
            f.box(("white", "lamp", B)[k % 3], x - .14, x + .14, y + .05, y + .35, -2.8, -2.5, (0, 3, 4, 5))
    f.box("white", (6.55 if turn > 0 else 20.9), (7.4 if turn > 0 else 21.65), 1.3, 1.9, -.2, -.1, (4,))
for k in range(3):
    f.box("lamp", 12.6 + k * 1.4, 12.8 + k * 1.4, 3.82, 3.87, -2.5, -2.3, (1, 2, 3, 4, 5))

# Great Windmill Street
f, W = h.use(1).f, h.W
T = H - f.up + .1
E = 10.0
rows = [(3.7, 6.0), (6.8, 9.0), (9.9, 12.1)]
ws = [R(a, lo, b, hi) for a, b in ((.95, 1.75), (2.8, 3.65), (5.2, 6.2), (7.6, 8.8)) for lo, hi in rows]
s1, s2, s3 = R(1.2, .05, 4.0, 2.6), R(5.4, .05, 9.1, 2.8), R(11.6, .05, 17.0, 3.1)
talls = [R(11.6, 4.3, 16.9, 12.6)]
h.face(Y, DEEP - 1.3, T - .3, ws + [s1, s2], 0, 0, E)
h.face(G, DEEP - 1.3, T - .3, talls + [s3], 0, E, W)
f.box("slate", 0, W, T - .3, T, -.5, .06)
for w in ws:
    h.pane(w, K, 2, 4, -.38, sill="stone")
x0, _, x1, _ = talls[0].bounds
h.pane(talls[0], G, 6, 1, -.38)
for lo in (5.1, 5.9, 8.0, 8.8, 11.0, 11.8):
    h.flat("sash", x0, x1, lo, lo + .05, -.355)
for lo in (6.7, 9.6):
    f.box(K, x0, x1, lo, lo + .5, -.39, -.05, (4,))
f.box(G, x0 - .25, x1 + .25, 4.0, 4.3, -.05, .25, (0, 4))
f.box(K, 4.45, 4.55, 0, T - .3, 0, .1, (1, 4))
for a, b in ((0, 1.2), (4.0, 5.4), (9.1, E)):
    h.flat(K, a, b, -.3, .3, .015)
    h.flat("stone", a, b, .3, .48, .02)
for w, c, n in ((s1, K, 4), (s2, "white", 3), (s3, K, 4)):
    a, _, b, top = w.bounds
    f.relief(K, w.buffer(.13, join_style="mitre").difference(w).intersection(R(0, 0, 99, 9)), .04, .04, "none")
    h.room(a, b, top)
    h.pane(w, K, n, 1, -.3, c, glass="clear", t=.09, rim=True)
    e = a + (b - a) / n if w is not s1 else a
    f.box(c, e, b, .05, .6, -.32, -.22, (0, 4))
    h.flat(c, a, b, top - .55, top - .45, -.27)
    if w is s2:
        f.box(c, a + .1, e - .05, .05, .7, -.32, -.25, (0, 4))
    h.goods(a + .4, b - .4, (.9, 1.7), ("white", "lamp", B, "wood"), 5)
for c in (.7, 3.2, 4.9, 6.9, 9.5):
    f.box(K, c - .13, c + .13, 3.1, 3.25, 0, .14, (4,))
    h.flat("lamp", c - .1, c + .1, 2.95, 3.08, .02)
near = h.near(0, 4)
dist = lambda d: h.near(0, d)
h.mass(3.9, [(near, H - .3, B, "slate"), (h.near(1, 2.5), H - .3, Y, "slate"), (dist(15), 23.4, B, "slate"), (dist(29), 19.5, B, "slate"), (dist(37), 17.5, G, "slate"),
             (dist(53), 20, B, "slate"), (dist(66), 17.4, Y, "slate"), (None, 15, Y, "slate")], B)
h.save()
