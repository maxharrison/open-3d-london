from mod_r3 import *

B, C = "brick", "stone"
h = Mod("104", LAMP | GREEN | {B: (0x86463a, 0, .9), C: (0xd2cec6, 0, .85), "iron": (0x24332e, .2, .5), "gold": (0xd08a3a, 0, .5), "red": (0x8a5a48, 0, .7)})
h.keep = ("green", "gold")
f = h.use("a")
W = h.W
H = 13.3
n, e = 5, .55
p = (W - e) / n
rows = ((4.3, 5.9), (6.8, 8.6), (10.0, 11.5))
wins = []
for k in range(n):
    a = e + k * p
    w = p - .85
    wins += h.wins(((a + .1, a + .1 + w * .2), (a + .22 + w * .2, a - .02 + w * .8), (a + .1 + w * .8, a + .1 + w)), rows)
grey = lambda k: C if k < 2 else "sash"
sh = []
for k in range(n):
    a = e + k * p
    d = {1: (a + .8, a + 2.1), 2: (a + .7, a + 2.1)}.get(k)
    sh.append(h.shop("a", a, a + p - .5, 2.85, C, "sash" if k == 0 else "iron", 3 if d else 1, d, riser=.35, count=4, goods=("iron", "sash", "red", "gold")))
h.wall(B, 0, W, 3.7, H - .6, wins)
h.wall(C, 0, W, DEEP, 3.7, sh)
for w in wins:
    wide = w.bounds[2] - w.bounds[0] > 1
    h.pane(w, B, 2 if wide else 1, 1 if wide else 2, sill=None, edge=.05)
for k in range(n):
    a = e + k * p
    for y0, _ in rows:
        f.box(B, a, a + p - .55, y0 - .14, y0, 0, .08, (0, 3, 4, 5))
    for y in (6.0, 9.75 - .25):
        pass
for k in range(n + 1):
    a = e + k * p - .5
    a, b = max(a, 0), min(a + .5, W)
    f.box(B, a, b, 3.7, 8.7, 0, .1, (0, 1, 4))
    f.box(C, max(a - .06, 0), min(b + .06, W), 8.55, 8.95, 0, .18)
f.box(C, 0, W, 8.95, 9.35, 0, .14)
f.box(C, 0, W, 9.35, 9.55, 0, .28)
f.box(C, 0, W, 11.9, 12.76, 0, .15)
f.row(C, .1, W - .1, .95, .28, 12.35, 12.75, .1, .75)
f.box(C, 0, W, 12.75, 13.05, -.45, .85)
f.box(C, 0, W, 13.05, H, -.45, 1.0)
at = h.sub("a", 1.2)
h.f = at
for k in range(n):
    a = e + k * p
    for q, r in ((.1, .5), (.75, 1.9), (2.15, 2.55)):
        h.pane(s.box(a + q, 13.6, a + r, 14.7), C, 1, 1, flush=True, sill=None, edge=.05)
at.box(C, 0, W, 15.2, 15.45, -.2, .15)
h.f = f
for k, t in ((0, "TALA"), (1, "TALA")):
    a = e + k * p
    h.quad("iron", a + .5, a + p - 1, 2.97, 3.4, .03)
    h.sign(t, a + .7, a + p - 1.2, 3.04, 3.33, .035, "sash", .19)
for k in (2, 3, 4):
    a = e + k * p
    f.box("iron", a, a + p - .5, 2.9, 3.35, 0, .05)
h.quad("green", 0, W, 3.6, 4.05, .05)
h.greens(0, W, 3.42, 4.3)
z = h.zone
h.finish([(z("a", -9, 60, 1.2, 17), 15.4, C, "slate"), (z("a", -9, 60, -1, 1.2), H - .1, C, "slate"), (None, 10.0, B, "slate")])
