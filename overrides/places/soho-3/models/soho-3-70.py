from big_r2 import *

Block.keep = ("lamp", "in")

B, K, C = "brick", "iron", "stone:slab"
h = Big("70", {B: (0x9b7d52, 0, .9), C: (0xc9c8c2, 0, .8), K: (0x2a2829, .2, .5), "sash": (0x35302f, .1, .5), "stucco": (0xe2dfd6, 0, .8),
               "panel": (0x54413a, 0, .7), "grey": (0x6f6d69, 0, .8), "lamp": (0xffe0b0, 0, .4), "in": (0xd8b88c, 0, .8), "wood": (0x8a6a48, 0, .7)}, 21.6, [0, 1, 2])
H, GH = 21.6, 5.5
F = [6.05 + 3.1 * k for k in range(5)]
t = .12
LOW = F[1]                     # windows above this are flat, which saves triangles
cut = lambda ws: [w[0] for w in ws if w[0].bounds[1] < LOW]


def win(x0, x1, k, lo=.35, hi=2.6, cols=1, solid=None):
    """A window of floor k with its dark sill. solid: (left, right) part that is a brown panel."""
    return R(x0, F[k] + lo, x1, F[k] + hi), cols, solid


def put(ws):
    f = h.f
    for w, cols, solid in ws:
        x0, y0, x1, y1 = w.bounds
        deep = y0 < LOW
        h.pane(w, B if deep else None, cols, 1, -.2 if deep else .01)
        if y0 < F[2]:
            h.flat("sash", x0, x1, y0 + .65, y0 + .72, -.18 if deep else .02)
        if solid:
            a, b = x0 + (x1 - x0) * solid[0], x0 + (x1 - x0) * solid[1]
            h.flat("panel", a, b, y0, y1, -.16 if deep else .03)
        if y0 < F[2]:
            h.flat(K, x0 - .08, x1 + .08, y0 - .12, y0, .03)


def back(x0, x1, deep, parts, wall=B):
    """The wall under the building, set back. parts: (left, right, foot, top, material, bars)."""
    d = -deep
    h.flat(wall, x0, x1, -.3, GH, d)
    for a, b, lo, hi, name, n in parts:
        h.flat(name, a, b, lo, hi, d + .02)
        for j in range(1, n):
            y = lo + (hi - lo) * j / n
            h.flat("sash", a, b, y - .02, y + .02, d + .03)


def under(i, x0, x1, deep):
    """Open the ground floor under the building, with its ceiling and floor."""
    f = h.f
    h.low.append(h.zone(i, x0, x1, 1, -deep - .01))
    f.box("grey", x0, x1, GH - .02, GH + .02, -deep, .0, (1, 2, 3, 4, 5))
    f.box("grey", x0, x1, -.1, .01, -deep, 0, (0, 2, 3, 4, 5))


def slab(x0, x1, k, out, pitch=1.3):
    f = h.f
    f.box(C, x0, x1, F[k] - .05, F[k] + .3, 0, out, (4,))
    if k < 1:
        h.rail(K, x0 + .05, x1 - .05, F[k] + .3, out - .06, pitch, 1.0)
    else:
        h.rail(K, x0 + .05, x1 - .05, F[k] + .3, out - .06, 99, 1.0)


# Ingestre Place
f, W = h.use(0).f, h.W
logs = [(6.5, 10.3), (10.8, 15.3), (25.2, 32.4), (32.9, 40.1)]
holes = [R(a, F[0] + .3, b, H - .35) for a, b in logs]
ws = []
for k in range(5):
    if k % 2 == 0:
        ws += [win(17.6, 19.4, k), win(21.8, 23.9, k, cols=1)]
    elif k == 1:
        ws += [win(16.6, 19.4, k, solid=(.62, 1)), win(20.6, 21.7, k), win(22.7, 23.9, k)]
    else:
        ws += [win(16.6, 18.3, k), win(20.5, 23.9, k, cols=2, solid=(0, .35))]
    ws += [win(41.3, 41.9, k), win(43.0, 44.6, k, cols=2)]
    ws += [win(1.0, 2.6, k, .1), win(3.6, 5.2, k, .1)]
h.face(B, GH, H, holes + cut(ws), 0, t, W)
put(ws)
for a, b in logs:
    h.cuts.append(h.zone(0, a, b, 1, -1.62))
    h.flat("glass", a, b, GH, H - .4, -1.6)
    n = 3 if b - a < 5 else 4
    for j in range(n + 1):
        c = a + (b - a) * j / n
        h.flat("panel" if j % 2 else "sash", max(a, c - .3), min(b, c + .3), GH, H - .4, -1.57)
    for k in range(5):
        f.box(B, a, b, F[k] - .35, F[k] + .3, -1.6, 0, (3, 4, 5))
        h.flat(C, a, b, F[k] + .16, F[k] + .3, .015)
        h.rail(K, a, b, F[k] + .3, -.05, 1.3 if k < 1 else 99)
    f.box("grey", a, b, H - .45, H - .3, -1.6, 0, (1, 2, 3, 4, 5))
for k in range(5):
    slab(.4, 5.9, k, 1.2)
f.box("stone", t, W, H, H + .08, -.5, .05)
white = [R(.7, .2, 2.9, 4.6), R(3.5, .2, 5.6, 4.6)]
h.face("stucco", DEEP, GH, white, 0, t, 6.1)
for w in white:
    h.pane(w, "stucco", 2, 1, -.35, K, t=.1, rim=True)
    h.flat(K, w.bounds[0], w.bounds[2], 3.9, 4.6, -.32)
h.face(B, DEEP, GH, [], 0, 40.6, W)
DG = 2.6
under(0, 6.1, 40.6, DG)
louvre, dark = "panel", K
back(6.1, 40.6, DG, [(7, 9.7, .1, 2.4, louvre, 4), (10.5, 11.9, .1, 2.4, louvre, 3), (12.9, 13.8, .1, 2.4, louvre, 3), (14.1, 15.2, .1, 2.4, louvre, 3),
     (21.5, 22.1, .1, 2.5, dark, 1), (22.5, 24.2, .1, 2.5, "glass", 1),
     (7, 8, 3, 4.8, "glass", 2), (8.5, 9.8, 3, 4.8, "glass", 2), (10.4, 12, 3, 4.8, "glass", 2), (12.9, 14.6, 3, 4.8, "glass", 2), (21.6, 23.4, 3, 4.9, "glass", 2),
     (26, 28.6, .9, 2.5, "glass", 2), (26.8, 30.4, 3.2, 4.8, "glass", 2), (30.2, 32, .9, 2.5, "glass", 2), (33, 36.5, 3.2, 4.8, "glass", 2), (34, 38.5, .9, 2.5, "glass", 2)])
f.box("stucco", 15.9, 16.5, 0, 5.0, -DG, -1.9, (0, 1, 4))
f.box("stucco", 20.2, 20.8, 0, 5.0, -DG, -1.9, (0, 1, 4))
f.box(C, 15.2, 21.4, 4.5, 5.45, -DG, -.3, (4,))
h.flat("lamp", 16.5, 20.2, 0, 4.5, -DG + .05)
h.flat("clear", 16.5, 20.2, 0, 4.5, -2.1)
for x in (16.5, 17.5, 18.33, 19.2, 20.1):
    h.flat(K, x, x + .1, 0, 4.5, -2.08)
for y in (2.5, 4.3):
    h.flat(K, 16.5, 20.2, y, y + .15, -2.08)
f.box("glass", 15.0, 21.6, 3.3, 3.36, -2.0, .1, ())
for x in (16.0, 20.6):
    f.box(K, x - .25, x + .25, 0, .7, -1.5, -1.0, (0,))
    f.lathe("green" if "green" in h.m.materials else "sash", x, -1.25, [(.25, .7), (.02, 2.2)], 5)
for x in (27.6, 33.2, 39):
    f.lathe(C, x, -.62, [(.5, 0), (.5, GH)], 8)
for a in (28.2, 34.2):
    h.rail(K, a, a + 4, 0, -2.2, .6, 1)

# Hopkins Street
f, W = h.use(1).f, h.W
ws = []
for k in range(5):
    ws += ([win(1.4, 1.9, k), win(2.5, 3.0, k)] if k == 0 else [win(1.4, 2.8, k)]) + [win(3.6, 4.5, k)]
    ws += [win(16.3, 18.1, k)] if k < 1 else [win(16.3, 19.2, k, cols=2)]
    ws += [win(21.2, 24.5, k, cols=2, solid=(.5, 1))] if k != 2 else [win(22.5, 24.6, k)]
doors = [(5.0, 9.3), (10.3, 15.4), (26.4, 32.6), (32.9, 39.4)]
glz = [R(a, F[k] + .3, b, F[k] + 2.7) for a, b in doors for k in range(5)]
h.face(B, GH, H, cut(ws) + [g for g in glz if g.bounds[1] < LOW], 0, 0, W - t)
put(ws)
for (a, b), out in zip(doors, (1.3, .9, 1.5, 1.5)):
    for k in range(5):
        h.pane(R(a, F[k] + .3, b, F[k] + 2.7), B if k < 1 else None, 4 if k < 1 else 2, 1, -.3 if k < 1 else .01, "sash", t=.12)
        slab(a - .1, b + .1, k, out)
f.box("stone", 0, W - t, H, H + .08, -.5, .05)
for k in range(5):
    w = R(40.6, F[k] + .35, 42.4, F[k] + 2.6)
    h.flat("glass", 40.6, 42.4, F[k] + .35, F[k] + 2.6, .012)
    h.flat("sash", 41.45, 41.55, F[k] + .35, F[k] + 2.6, .02)
h.face("stucco", DEEP, GH, [R(40, .2, 43.5, 4.6)], 0, 39.5, W - t)
h.pane(R(40, .2, 43.5, 4.6), "stucco", 2, 1, -.35, K, t=.1, rim=True)
garage = [R(34.2, .05, 39, 2.9), R(33.8, 3.5, 38.8, 5.1)]
h.face(B, DEEP, GH, garage, 0, 26.5, 39.5)
h.pane(garage[0], B, 1, 6, -.25, "sash", glass="panel")
h.pane(garage[1], B, 4, 1, -.25, "sash")
under(1, 0, 26.5, DG)
back(0, 26.5, DG, [(5, 9, 3, 4.6, "glass", 1), (5, 9, .2, 2.5, "glass", 1),
     (11.6, 12.9, 3.1, 4.9, "glass", 2), (13.1, 13.5, 3.1, 4.9, "glass", 1), (14.2, 15.5, 3.1, 4.9, "glass", 2), (16.4, 18, 3.1, 4.9, "glass", 1), (19.2, 20.8, 3.1, 5.3, "glass", 2),
     (11.6, 12.8, .3, 2.5, "glass", 1), (13.1, 13.5, .3, 2.5, "panel", 1), (14.2, 15, .3, 2.5, "glass", 1), (15.9, 18.1, .05, 2.5, K, 1), (19.2, 20.8, .3, 2.5, "glass", 1),
     (20.9, 24, 0, 5.3, "stucco", 1), (21.5, 23.4, .05, 2.5, "lamp", 1), (21.5, 23.4, 2.9, 5.2, "glass", 2), (24.3, 26, .05, 2.5, K, 1), (24.3, 26, 3.2, 5.2, "glass", 2)])
f.box(K, 21.3, 23.6, 2.65, 2.8, -DG, -1.3)
f.box(B, 9.5, 10.6, DEEP, GH, -DG, 0, (1,))
for x in (.8, 4.4):
    f.lathe(C, x, -.62, [(.5, 0), (.5, GH)], 8)
for a, b in ((5, 9.4), (10.8, 15), (19, 21)):
    h.rail(K, a, b, 0, -1.6, .5, 1)

# Broadwick Street
f, W = h.use(2).f, h.W
k1 = [(4.1, 5.35), (6.85, 7.3), (8.3, 10.5, .55, .8), (11.5, 12.3), (12.8, 13.25), (14.7, 15.5), (16.4, 18.7, .35, 1), (19.6, 20.9), (21.4, 22.75, .3, 1)]
k2 = [(.5, 1.2), (4.55, 5.35), (6.6, 7.35), (8.3, 9.6), (10.1, 10.6), (11.5, 12), (13.7, 15.5, 0, .33), (16.5, 18.0, 0, .5), (19.6, 20.4), (21.4, 22.7)]
ws = []
for k in range(5):
    for a, b, *q in (k2 if k % 2 else k1):
        ws.append(win(a, b, k, solid=tuple(q) or None))
h.face(B, GH + .35, H, cut(ws), 0, t, W - t)
put(ws)
f.box("panel", t, W - t, GH, GH + .35, -.4, .1, (4,))
f.box("stone", t, W - t, H, H + .08, -.5, .05)
shops = [(1.2, 5.4), (6.4, 8.8), (9.7, 13.8), (14.7, 17.2), (17.9, 22.1)]
holes = [R(a, .12, b, 4.75) for a, b in shops]
h.face("stucco", DEEP, GH, holes, 0, t, W - t)
for (a, b), w in zip(shops, holes):
    h.room(a, b, 4.75, 2.6)
    n = 2 if b - a > 3 else 1
    h.pane(w, K, n, 1, -.3, K, glass="clear", t=.3)
    f.box("panel", a, b, 3.9, 4.75, -.34, -.26, (4,))
    for x in (a + .25, b - .33) if n == 1 else (a + .25, (a + b) / 2 + .25):
        h.flat("lamp", x, x + .1, .2, 3.9, -.5)
    if n == 1:
        h.flat(K, a, b, 2.1, 2.22, -.26)
        h.flat(K, (a + b) / 2 - .05, (a + b) / 2 + .05, .12, 2.1, -.26)
    h.goods(a + .5, b - .5, (1.2,), ("stucco", "grey", "wood"), 2, size=.6)
f.box(K, 10.3, 13.2, 2.9, 3.24, -.28, -.24, (0, 1, 3, 4, 5))
h.word("AXEL ARIGATO", 11.75, 2.95, .24, -.235, "stucco", 2.8)
far = h.near(2, 3)
h.mass(GH, [(h.near(0, 2).union(far), H - .2, B, "slate"), (h.near(0, 6), 24.6, B, "slate"), (h.near(0, 17), 31, B, "slate"), (h.near(0, 21), 26, B, "slate"), (None, H - .2, B, "slate")], B)
h.save()
