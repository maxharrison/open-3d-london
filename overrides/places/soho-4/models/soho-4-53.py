from big_r4 import *


def flat(f, x0, x1, h0, h1, d, cols=1, rows=1, frame="sash", glass="glass", edge=.07, bar=.05):
    """A window on a plane at depth d, without a hole."""
    f.relief(frame, s.box(x0, h0, x1, h1), d, d, "none")
    w, t = (x1 - x0 - 2 * edge + bar) / cols, (h1 - h0 - 2 * edge + bar) / rows
    for i in range(cols):
        for k in range(rows):
            a, b = x0 + edge + i * w, h0 + edge + k * t
            f.relief(glass, s.box(a, b, a + w - bar, b + t - bar), d + .02, d + .02, "none")


def shade(f, name, x0, x1, top, low, out, drop=.2):
    """An awning of few triangles."""
    f.m.hexa(name, [f.at(x0, top - .05, 0), f.at(x1, top - .05, 0), f.at(x1, low - .05, out), f.at(x0, low - .05, out),
                    f.at(x0, top, 0), f.at(x1, top, 0), f.at(x1, low, out), f.at(x0, low, out)], (2,))
    if drop:
        f.box(name, x0, x1, low - drop, low, out - .03, out, (0, 1, 3, 5))


def shop(h, shape, wall, cols, rows=1, frame="iron", d=-.16):
    h.win(shape, wall, cols, rows, d, None, frame, False, "clear")


C, K, P, G = "stone", "brick", "stucco:pale", "stone:dark"
h = Big("53", BASE | {C: (0xa9a497, 0, .85), K: (0x4b3c36, 0, .9), P: (0xbcb6a8, 0, .8), G: (0x7f7a70, 0, .9), "iron": (0x1f2124, .2, .6),
                      "in": (0xb08a5c, 0, .8), "copper": (0x6b4638, .2, .6), "sash": (0xd0cdc2, 0, .6), "wood": (0x5a3a28, 0, .7), "lamp": (0xffa84a, 0, .4)},
        {"a": ("53a", "53a", 0, 27.45)})
Z = h.zone
A, B = 12.5, 18.2
HS, HG, HB = 16.4, 17.4, 17.6
h.mass([(Z("a", -60, 60, 3, 60), 23.4, "slate", "slate"), (Z("a", -60, A, -1, 3), 16.1, C, "slate"), (Z("a", A, B, -1, 3), 17.1, C, "slate"), (None, 17.3, K, "slate")],
       [("a", 7.3, 11.4, 4.0, "in", "wood"), ("a", 12.9, 17.6, 3.0, "in", "wood"), ("a", 19.0, 23.2, 3.3, "in", "wood")])
f = h.use("a")
W = h.W
# the pale stone house
wide = [(1.4, 4.5), (7.6, 10.7)]
FS = ((5.55, 7.45), (8.75, 10.6), (12.0, 13.85))
ups = [s.box(a, lo, b, hi) for lo, hi in FS for a, b in wide]
mid = [s.box(5.45, lo, 6.65, hi) for lo, hi in FS]
show = s.box(7.45, .75, 10.95, 3.95)
left = [s.box(1.0, 0, 2.5, 3.0), s.box(2.95, 0, 3.9, 3.0), s.box(1.0, 3.2, 3.9, 3.95)]
door, light = s.box(5.35, 0, 6.75, 2.85), s.box(5.35, 3.05, 6.75, 3.9)
h.face(C, DEEP, HS, ups + mid + [show, door, light] + left, 0, 0, A)
for w in ups:
    h.pane(w, C, 3, 2, -.25, .08, .08, sill=None, split=.68)
    a, lo, b, hi = w.bounds
    f.box(C, a - .15, b + .15, lo - .22, lo - .02, 0, .2)
    f.relief(G, s.box(a + .1, lo - .6, b - .1, lo - .5), .01, .01, "none")
for w in mid:
    h.pane(w, C, 2, 1, -.25, .08, sill=None)
for a, b in ((.1, .9), (11.2, 12.2), (4.75, 5.15), (6.95, 7.35)):
    f.box(C, a, b, 5.3, 14.4, 0, .1, (0, 1, 4))
    f.box(C, a - .08, b + .08, 13.5, 14.4, 0, .3)
f.cornice(C, 0, A, 4.8, 5.3, .15, ends=False)
for y, r in ((8.4, 1.05), (11.75, .9)):       # balconies in the middle
    bow = lambda e: [(6.05 + (r + e) * np.cos(t), .85 * np.sin(t)) for t in np.linspace(0, np.pi, 6)]
    q = [f.a + f.along * x + f.out * d for x, d in bow(.1)]
    f.m.prism(C, q, y - .15, y + .05)
    f.m.prism(C, [f.a + f.along * x + f.out * d * .5 for x, d in bow(-.3)], y - .5, y - .15)
    edge = [f.a + f.along * x + f.out * d for x, d in bow(0)]
    for u, v in zip(edge, edge[1:]):
        g = Front(h.m, u, v, inside=f.a + f.along * 6.05 - f.out)
        g.railing("iron", 0, g.length, y + .05, y + .95, 0, .17)
f.cornice(G, 0, A, 14.5, 15.0, .5)
f.box(G, -.0, A, 15.0, 15.15, 0, 1.3, (4,))
f.box(C, 0, A, 15.15, 15.75, -.3, 1.4, (4,))
f.box(G, 0, A, HS - .05, HS + .05, -.45, .05)
f.cornice(C, 7.3, 11.1, 4.0, 4.2, .12)
shop(h, show, C, 2, 1, "sash")
f.box("sash", 7.45, 10.95, 3.05, 3.15, -.16, -.1)
f.box("iron", 7.5, 10.9, .15, .55, 0, .04)
f.box(C, 7.3, 11.1, .62, .75, 0, .14)
h.leaves(door, C, "sash", 2, -.3, "glass", .25, .2)
h.pane(light, C, 2, 1, -.3, sill=None)
h.leaves(left[0], C, G, 2, -.3, "glass", 1.0, .2)
h.cheeks(C, left[1], -.3)
f.relief(G, left[1], -.3, -.3, "none")
for k in range(9):
    f.relief("iron", s.box(3.0, .3 + .28 * k, 3.85, .36 + .28 * k), -.29, -.29, "none")
h.pane(left[2], C, 3, 1, -.2, sill=None)
h.table(8.6, -1.1)
h.table(10.0, -1.4)
# the glass house
g0, g1 = 12.75, 17.35
FG = ((5.3, 7.95), (8.7, 11.3), (12.1, 14.75), (15.6, 17.1))
bay = [s.box(g0, lo, g1, hi) for lo, hi in FG]
low = s.box(g0, .05, g1, 2.9)
h.face(P, DEEP, HG, bay + [low], 0, A, B)
bars = (g0, g0 + .85, g0 + 2.4, g0 + 3.95, g1)
for w in bay:
    _, lo, _, hi = w.bounds
    h.cheeks(P, w, -.25)
    for a, b in zip(bars, bars[1:]):
        flat(f, a, b, lo, hi, -.25, 1, 1, "iron", edge=.09)
    f.box("iron", g0, g1, lo - .08, lo + .06, -.24, .06, (3, 4, 5))
for a in bars[1:-1]:
    f.box("iron", a - .05, a + .05, 5.2, 15.0, 0, .1, (0, 1, 4))
    f.box(P, a - .07, a + .07, 15.0, 17.7, -.2, .2, (0, 4))
f.box(P, 17.45, B, 0, HG, 0, .1, (0, 1, 4))
shop(h, low, P, 4)
f.box("wood", g0, g1, .05, .65, -.16, -.08)
f.box("copper", g0 - .1, g1 + .1, 3.3, 3.9, 0, .15)
for k in range(5):
    f.box("iron", g0 + k * .95 + .1, g0 + k * .95 + .14, 3.3, 3.9, .15, .16)
f.box(P, g0 - .1, g1 + .1, 3.95, 4.45, 0, .12)
h.lights(g0, g1, 2.2, -1.0, 5)
f.row("wood", g0, g1, .9, .55, .7, .78, -1.5, -.9)
f.box("lamp", 12.15, 12.3, 1.5, 2.4, .0, .1)
# the brown brick house
w3 = [(19.1, 20.7), (21.95, 23.55), (24.8, 26.4)]
ups = [s.box(a, lo, b, hi) for lo, hi in ((5.2, 7.8), (8.6, 11.1), (12.0, 14.6)) for a, b in w3]
h.face(K, 4.7, HB, ups, 0, B, W)
for k, w in enumerate(ups):
    a, lo, b, hi = w.bounds
    h.pane(w, K, 2, 1, -.35, .08, sash="iron", sill=None)
    shade(f, "iron", a + .05, b - .05, hi - .05, hi - .85, .95, 0)
    f.box(P, a - .1, b + .1, lo - .12, lo, 0, .1, (0, 3, 4, 5))
    if k < 3:
        for y in (.1, .28, .46, .64):
            f.relief("iron", s.box(a, lo + y, b, lo + y + .06), .02, .02, "none")
f.cornice(G, B, W, 15.4, 16.0, .3)
f.cornice(G, B, W, 16.6, HB + .05, .7)
win, pas, gate = s.box(19.3, .05, 20.55, 3.15), s.box(22.05, 0, 22.95, 3.2), s.box(24.5, 0, 25.9, 3.1)
h.face(P, DEEP, 4.7, [win, pas, gate], 0, B, W)
f.cornice(P, B, W, 4.4, 4.8, .14, ends=False)
shop(h, win, P, 1, 2)
h.leaves(pas, P, "iron", 1, -.35, "glass", .2, .7)
h.cheeks(P, gate, -.2)
f.relief(G, gate, -.2, -.2, "none")
for k in range(10):
    f.relief("iron", s.box(24.55, .2 + .28 * k, 25.85, .27 + .28 * k), -.19, -.19, "none")
f.box("iron", 23.7, 26.3, 3.3, 4.15, 0, .14)
h.sign("EL PASTOR", 23.8, 26.2, 3.5, 3.95, .14, "sash", .17)
f.box("copper", 21.2, 21.9, .8, 1.7, 0, .1)
for a in (21.5, 24.1):
    f.box("lamp", a - .15, a + .15, 2.1, 2.45, 0, .14)
h.table(20, -1.3)
h.save()
