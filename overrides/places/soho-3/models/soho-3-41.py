from big_r2 import *

B, P, C = "brick", "stucco:paint", "stucco"
h = Big("41", {B: (0x76574a, 0, .9), P: (0xc4bfb2, 0, .85), C: (0xc6b8a7, 0, .85), "stone": (0x8f8478, 0, .85), "sash": (0x4b5655, .1, .6),
               "green": (0x6cc24a, 0, .6), "dark": (0x4c8f34, 0, .6), "blue": (0x5d7d9b, .2, .5), "yellow": (0xe0a81e, 0, .5), "iron": (0x2b2c2e, .2, .5)}, 16.5, [0, 1])
H = 16.5
f, W = h.use(0).f, h.W
rows = [(5.3, 7.5), (9.2, 11.4), (13.1, 15.3)]
mids = [2.7, 7.9, 13.2, 18.5, 23.8, 29.3, 35.1, 41.4]
half = [1.7, 1.75, 1.75, 1.75, 1.75, 1.85, 1.95, 2.15]
piers = [.3] + [(a + b) / 2 for a, b in zip(mids, mids[1:])] + [44.7]
wins = [R(c - q, a, c + q, b) for c, q in zip(mids, half) for a, b in rows]
door = R(38.3, 0, 44.1, 4.15)
split = 37.9
h.face(P, 8.3, H, [w for w in wins if w.bounds[0] < split and w.bounds[1] > 8], 0, 0, split)
h.face(B, 8.3, H, [w for w in wins if w.bounds[0] > split and w.bounds[1] > 8], 0, split, W)
h.face(B, DEEP, 8.3, [w for w in wins if w.bounds[1] < 8] + [door])
for w in wins:
    x0, y0, x1, y1 = w.bounds
    h.pane(w, B if y0 < 8 or x0 > split else P, 6, 4, -.2)
    f.box("stone", x0 - .1, x1 + .1, y0 - .13, y0, -.05, .08, (0, 4))
for c in piers:
    n = B if c > 37 else P
    f.box(B, c - .38, c + .38, 4.6, 8.3, 0, .1, (4,))
    f.box(n, c - .38, c + .38, 8.3, H - .6, 0, .1, (4,))
for a in (7.95, 11.95, 15.75):
    f.box("stone", 0, 45.2, a, a + .14, 0, .14, (4,))
f.box("blue", 0, 45.2, H - .3, H + .1, -.5, .2)
f.box("stone", 37.9, 44.6, 4.2, 4.45, 0, .15, (4,))
f.reveal(B, door, -.25, 0)
h.flat("green", 38.3, 44.1, 0, 4.15, -.25)
h.flat("dark", 38.3, 44.1, 3.62, 3.68, -.24)
for k in range(1, 12):
    h.flat("dark", 38.3, 44.1, k * .3, k * .3 + .035, -.24)
f.box(B, 45.2, W, DEEP, 17.9, -.45, .12)
f.box("stone", 44.95, 45.1, 3.4, 16.3, .1, .2, (4,))
# the corner on Brewer Street, and the two walls beside it that its pictures show from the side
TOP = 15.6
g, W1 = h.use(1).f, h.W
up = g.up


def plates(f, word, c, high, first, step):
    for k, ch in enumerate(word):
        y = first - k * step
        f.box("yellow", c - high / 2, c + high / 2, y, y + high, 0, .13, (4,))
        q = high * .16
        h.f = f
        h.sign(ch, c - high / 2, c + high / 2, y + q, y + high - q, .13, "iron", .2)


h.face(C, DEEP - 1, TOP, [], 0)
g.box(C, .5, W1 - .5, 5.05, 5.2, 0, .2, (4,))
g.box(C, .55, W1 - .55, 3.55, 4.25, 0, .15, (4,))
g.relief("stone", R(.8, 0, W1 - .8, 3.2).difference(R(.9, 0, W1 - .9, 3.1)), .02, .02, "none")
h.flat(P, .9, W1 - .9, 0, 3.1, .015)
g.box("iron", W1 - 1.15, W1 - 1.08, 1, 1.12, .01, .06, (4,))
plates(g, "PARKING", W1 / 2, .66, 13.1, 1.14)
for a, b, left in (((529513.95, 180871.48), (529517.23, 180871.43), True), ((529519.85, 180873.36), (529520.25, 180876.86), False)):
    f = h.extra(a, b, up)
    L = f.length
    f.relief(C, R(0, -1, L, TOP), .01, .01, "none")
    c = L - .75 if left else .75
    plates(f, "NCP", c, .5, 10.3, .95)
    e = L - 2.0 if left else 2.0
    for lo, hi in ((5.1, 6.6), (8.0, 9.6), (11.1, 12.7)):
        w = R(e - .45, lo, e + .45, hi)
        h.pane(w, None, 2, 3, .03, rim=True)
    h.flat(P, e - .9, e + .9, 0, 3.0, .02)
for a, b in (((529513.95, 180871.48), (529517.23, 180871.43)), ((529517.23, 180871.43), (529519.85, 180873.36)), ((529519.85, 180873.36), (529520.25, 180876.86))):
    f = h.extra(a, b, up)
    f.box(C, 0, f.length, 4.75, 5.05, -.1, .14, (4,))
    f.box(C, 0, f.length, TOP - .5, TOP, -.4, .12)
south = s.box(-60, -200, 60, 882 - 945)
h.mass(4.5, [(south, up + TOP - .05, C, "slate"), (h.near(0, 5), H - .3, B, "slate"), (h.near(0, 13), 18.2, B, "slate"), (None, 14.8, B, "slate")], B)
h.save()
