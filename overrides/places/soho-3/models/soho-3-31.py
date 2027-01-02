from big_r2 import *

Block.keep = ("wood", "lamp", "stone:grey")

S, B, G, K = "stucco", "stone:brown", "stone:grey", "iron"
h = Big("31", {S: (0xc9bfae, 0, .85), B: (0x8d7068, 0, .85), G: (0x66656a, 0, .7), K: (0x1b1c1f, .2, .5), "sash": (0x3a4046, .2, .5),
               "wood": (0x4a3024, 0, .6), "lamp": (0xffc97a, 0, .4), "white": (0xeeebe4, 0, .6), "stone": (0xa9a294, 0, .8)}, 18, [0, 1], False)
H, W = 18, h.use(0).W
mid = [W / 2 + k * 5.17 for k in (-2.5, -1.5, -.5, .5, 1.5, 2.5)]
rows = [(4.95, 7.0), (8.3, 10.25), (11.65, 13.6), (15.0, 16.85)]
bands = [(7.2, 8.15), (10.5, 11.5), (13.9, 14.85)]


def bracket(c, a, b, out):
    f = h.f
    f.box(B, c - .6, c + .6, a + .08, a + .42, out - .1, out + .1, (1, 3, 4, 5))
    f.box(B, c - .36, c + .36, a - .05, b + .12, out - .1, out + .16, (0, 1, 3, 4, 5))
    f.box(G, c - .15, c + .15, a - .22, b + .16, out - .1, out + .26, (1, 3, 4, 5))


# Brewer Street
f = h.f
pairs = [R(c - 1.5, a, c + 1.5, b) for c in mid for a, b in rows]
wins = []
for k, (a, b) in enumerate(rows):
    for c in (1.55, W - 1.55):
        half = .75 if k == 0 else .45
        wins.append(R(c - half, a, c + half, b))
shops = [R(c - 2, .12, c + 2, 3.55) for c in mid]
porch = R(.8, 0, 2.2, 3.5)
h.face(S, DEEP, H, wins + pairs + shops + [porch])
for w in pairs:
    x0, y0, x1, y1 = w.bounds
    c = (x0 + x1) / 2
    h.pane(w, S, 1, 3, -.18)
    f.box(S, c - .2, c + .2, y0, y1, -.18, 0, (0, 1, 4))
    for q in (-.85, .85):
        h.flat("sash", c + q - .022, c + q + .022, y0, y1, -.155)
for w in wins:
    h.pane(w, S, 2, 3, -.18)
f.reveal(S, porch, -.4, 0)
h.flat("stone", .8, 2.2, 0, 3.5, -.4)
f.box(B, 0, W, 4.72, 4.95, 0, .14, (4,))
f.box(B, 0, W, 3.75, 3.83, 0, .05, (4,))
for a, b in bands:
    f.box(S, 3, W - 3, a, b, 0, .14, (4,))
    f.box(B, 2.95, W - 2.95, b, b + .1, 0, .2, (4,))
    f.box(B, 2.95, W - 2.95, a - .08, a, 0, .17, (4,))
    for q in (0, W - 2.95):
        f.box(B, q, q + 2.95, b - .1, b, 0, .06, (4,))
    for c in mid:
        bracket(c, a, b, .14)
f.box(B, 0, W, 17.15, 17.95, 0, .2, (4,))
for k in range(13):
    c = W / 2 + (k - 6) * 2.585
    f.box(B, c - .45, c + .45, 17.05, 18.05, .1, .36, (1, 3, 4, 5))
h.parapet(S, H, "stone")
piers = [0] + [c + q for c in mid for q in (-2, 2)] + [W]
for a, b in zip(piers[::2], piers[1::2]):
    if a == 0:
        h.flat(K, 2.2, b, -.3, .9, .015)
        h.flat(K, 0, .8, -.3, .9, .015)
    else:
        h.flat(K, a, b, -.3, .9, .015)
for k, c in enumerate(mid):
    h.room(c - 2, c + 2, 3.55)
    h.pane(shops[k], K, (3, 3, 1, 3, 2, 2)[k], 1, -.3, K, glass="clear", t=.08)
    f.box(K, c - 2, c + 2, 2.9, 3.55, -.3, -.22, (0, 4))
    h.flat("lamp", c - 1.6, c + 1.6, 2.75, 2.82, -2.55)
    if k in (0, 1):
        h.word("C.P.", c, 3.02, .4, -.21, "white", 1.6)
    if k == 3:
        h.word("THIRD SPACE", c, 3.05, .34, -.21, "white", 3.4)
        for q in (.2, .5, .8, 1.1):
            h.flat("lamp", c + q, c + q + .08, .1, 2.7, -2.5)
    if k in (0, 1, 3):
        h.goods(c - 1.7, c + (1.7 if k != 3 else 0), (1.2,), ("white", "wood", G), 3, size=.4)
# the storey that stands back
for c in mid:
    for q in (-1.4, .2):
        h.flat("glass", c + q, c + q + 1.2, 18.75, 20.6, -1.85)

# Sherwood Street
f, W = h.use(1).f, h.use(1).W
cols = [(.2, 1.7), (10.3, 11.0), (12.8, 14.8), (17.9, 20), (23.8, 25.8)]
wins = [R(a, lo, b, hi) for a, b in cols for lo, hi in rows[:1]]
high = [R(a, lo, b, hi) for a, b in cols for lo, hi in rows[1:]]
louvre = R(5.4, 5.3, 8.7, 6.6)
ports = [R(0.3, -1.08, 1.9, 3.35), R(3.8, -1.08, 10.4, 3.45), R(12.6, -1.08, 20.6, 3.45), R(23.3, -1.08, W - .3, 3.45)]
h.face(S, DEEP - 1.1, H, wins + ports + [louvre])
for w in wins:
    h.pane(w, S, 2, 4, -.2)
for w in high:                     # behind the long balconies, so flat
    h.pane(w, None, 2, 2, .01)
h.pane(louvre, S, 1, 4, -.2, K, glass=G, t=.08)
f.box(B, 0, W, 4.72, 4.95, 0, .14, (4,))
f.box(B, 0, W, 4.0, 4.08, 0, .05, (4,))
for a, b in bands:
    for x0, x1 in ((.05, 3.2), (11.2, W)):
        f.box(S, x0, x1, a, b, 0, 1.0, (4,))
        f.box(G, x0, x1, b, b + .09, .85, 1.06, (4,))
        f.box("white", x0, x1, a - .03, a + .1, .9, 1.06, (4,))
    for c in (2.9, 11.4, 22.8):
        bracket(c, a, b, 1.0)
f.box(B, 0, W, 17.15, 17.95, 0, .8, (4,))
h.parapet(S, H, "stone")
for p in ports:
    x0, y0, x1, y1 = p.bounds
    f.up = -1.08
    h.room(x0, x1, y1 + 1.08, 2.8, "in", "stone")
    f.reveal(B, R(x0, 0, x1, y1 + 1.08), -.42, 0)
    n = max(1, int((x1 - x0) / 2))
    for k in range(n):
        c = x0 + (k + .5) * (x1 - x0) / n
        f.box("lamp", c - .6, c + .6, y1 + 1.0, y1 + 1.06, -2.1, -.9, (1, 2, 3, 4, 5))
    f.up = 0
f.up = -1.08
h.flat(K, 6.2, 9.4, 0, 3.6, -2.75)
for c in (7.3, 8.25):
    h.flat("glass", c - .38, c + .38, .1, 2.6, -2.73)
h.flat("wood", 4.4, 5.3, 0, 3.4, -2.75)
h.flat("wood", 12.8, 16.6, 0, 3.6, -2.75)
h.flat("wood", 18.2, 19, 0, 3.6, -2.75)
for c in (5.8, 17.4, 24.2):
    h.flat("lamp", c - .15, c + .15, 2.3, 2.45, -2.74)
for a, b in ((0, .3), (1.9, 3.8), (10.4, 12.6), (20.6, 23.3), (W - .3, W)):
    h.flat(K, a, b, -.3, 1.1, .015)
f.box("white", 5.4, 8.7, 4.55, 5.2, 0, .08, (4,))
h.word("12 SHERWOOD ST", 7.05, 4.74, .27, .08, K, 3.1)
back = h.near(0, 2).union(h.near(1, 2))
h.mass(3.6, [(back, 17.7, S, "slate"), (None, 28.3, S, "slate")], S)
h.save()
