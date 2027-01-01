from big_r1 import *

B, S, D, R = "brick", "stone", "sash:dark", "sash:red"
h = Big("42", BASE | {B: (0x7a4b40, 0, .9), S: (0xbcb1a0, 0, .85), D: (0x3c3a38, .1, .5), R: (0xb02238, 0, .5), "in": (0xcfcabc, 0, .8), "wood": (0x80603f, 0, .7), "sash": (0xd6cfc0, 0, .6)}, 19.3)
h.use(0)
h.room(1.8, 10.5, 3.6, 2.6)
h.f.box("wood", 3.8, 9.8, .05, 1.1, -2.3, -1.8, (0, 4))
h.use(1)
h.room(3.0, 8.95, 3.6, 1.6)
h.f.box("wood", 3.6, 6.4, .05, 1.1, -1.5, -1.1, (0, 4))
h.use(0)
o = h.j["origin"]
p, q = [(x - o[0], y - o[1]) for x, y in ((529757.8, 180920.57), (529759.48, 180918.74))]
g = Front(h.m, p, q, inside=h.mid)
corner = h.plan.intersection(s.LineString([p, q]).buffer(2.4, cap_style="square"))
h.solid([(h.plan, 19.0, S, "slate")])
h.prism(S, corner.difference(h.strips(.42)), 18.9, 22.3, "slate")
rows = [(8.95, 11.1), (12.1, 14.4), (15.6, 17.9)]


def lights(faces, rs, aprons=True):
    for w in faces:
        L = w.length
        for k, (a, b) in enumerate(rs):
            m = .13
            x = s.box(m, a, L - m, b) if k or not aprons else curve(L / 2, L / 2 - m, a, b - min(L / 2 - m, .45), min(L / 2 - m, .45), 4)
            h.pane(x, "sash", 1, 2, .02, .05, f=w)
        if aprons:
            for a, b in ((11.35, 11.85), (14.7, 15.3)):
                w.relief(B, s.box(0, a, L, b), .03, .03, "none")


# Dean Street and Shaftesbury Avenue.
for i in (1, 0):
    h.use(i)
    f, W = h.f, h.W
    if i == 0:
        arches = [curve(4.9, 1.38, 4.9, 6.1, 1.4, 8), curve(8.4, 1.4, 4.9, 6.1, 1.4, 8)]
        shops = [s.box(1.9, .7, 2.85, 3.5), s.box(3.3, .7, 6.5, 3.5), s.box(7.0, .7, 10.3, 3.5)]
        bays, brick = [(4.9, 1.4), (8.4, 1.4)], [(2.45, 3.45), (6.35, 6.95), (9.85, W)]
        extra = []
    else:
        arches = [curve(4.3, 1.35, 4.9, 6.1, 1.35, 8)]
        shops = [s.box(3.2, .7, 6.7, 3.5), s.box(7.2, .7, 8.9, 3.5)]
        bays, brick = [(4.3, 1.45)], [(0, 2.8), (5.8, 8.4)]
        extra = [1.5]
    gate = [] if i == 0 else [curve(1.75, .6, 0, 2.7, .6, 6)]
    h.face(S, DEEP, 19.3, shops + arches + gate)
    for w in shops:
        h.shop(w, S, D, max(1, round((w.bounds[2] - w.bounds[0]) / 1.05)), -.16, .06, 2.6)
    h.deep(arches, S, D, 3, 2, -.25, b=.05)
    for w in gate:
        f.reveal(S, w, -.3, 0)
        f.relief(D, w, -.3, -.3, "none")
        for k in range(5):
            f.relief("iron", s.box(1.2, .2 + k * .55, 2.3, .5 + k * .55), -.27, -.27, "none")
    for a, b in brick:
        for y0, y1 in ((8.8, 11.3), (11.6, 14.6), (14.9, 17.9)):
            f.relief(B, s.box(a, y0, b, y1), .03, .03, "none")
    for x in extra:
        for k, (a, b) in enumerate(rows):
            w = s.box(x - .5, a + .2, x + .5, b - .2)
            f.relief(S, w.buffer(.2, join_style="mitre"), .05, .05, "none")
            h.pane(w, "sash", 1, 2, .07, .05)
        h.pane(s.box(x - .5, 5, x + .5, 7), "sash", 1, 2)
    for c, half in bays:
        lights(h.bay(c, half, half * .45, .55, 8.7, 18.3, S, S, S, .8), rows)
        f.box(S, c - .25, c + .25, 7.55, 7.95, 0, .2, (4,))
    if i == 0:
        f.box(S, 6.4, 6.9, 15.6, 17.9, 0, .2, (1, 4))
        lights(h.bay(1.2, 1.1, .6, .4, 8.5, 22.2, S, S, S, .6), rows + [(19.7, 21.5)])
        lights(h.bay(1.2, 1.1, .6, .22, 4.7, 8.1, S, S), [(5.0, 7.7)], False)
    # Ledges, and the cornice that carries the gable.
    f.cornice(S, 0, W, 3.9, 4.5, .15, ends=False)
    f.cornice(S, 0, W, 8.1, 8.6, .5)
    f.cornice(S, 0, W, 18.3, 19.3, .7)
    x0, x1 = (5.3, 10.5) if i == 0 else (3.2, 6.9)
    f.box(R, x0, x1, 3.56, 3.94, 0, .18, (4,))
    h.sign("BEA", x0 + .15, x0 + 1.25, 3.62, 3.88, .18, "sash", .17)
    for a in ((1.35, 2.9, 6.6, 10.4) if i == 0 else (2.5, 6.8, 8.95)):
        h.strip(S, a, a + .32, 0, 3.55, .1)
        f.box(S, a - .05, a + .37, 3.2, 3.56, 0, .16, (4,))
    for w in shops:
        a, _, b, _ = w.bounds
        f.relief("slate", s.box(a + .25, .15, b - .25, .5), .01, .01, "none")
    c, half, rise = (6.65, 3.35, 3.5) if i == 0 else (4.3, 2.1, 2.9)
    gable = curve(c, half, 19.2, 19.3, rise, 10)
    f.relief(B, gable, -.5, .02)
    f.relief(B, gable, -.5, -.5, "none")
    f.relief(S, gable.difference(curve(c, half - .25, 19.2, 19.3, rise - .25, 10)), .06, .06, "none")
    f.m.add(B, [t[::-1] for t in [f.map(np.asarray(s.geometry.polygon.orient(z).exterior.coords)[:3], -.5) for z in s.get_parts(s.constrained_delaunay_triangles(gable))]] if not f.flip else
            [f.map(np.asarray(s.geometry.polygon.orient(z).exterior.coords)[:3], -.5) for z in s.get_parts(s.constrained_delaunay_triangles(gable))])
    n = 4 if i == 0 else 2
    f.relief(S, s.box(c - n * .48, 19.3, c + n * .48, 21.2), .05, .05, "none")
    for k in range(n):
        x = c + (k - (n - 1) / 2) * .88
        h.pane(curve(x, .33, 19.5, 20.5, .33, 4), D, 1, 1, .08, .04)
    f.box(S, c - .2, c + .2, 19.3, 19.3 + rise + .2, 0, .14, (4,))
    f.lathe(S, c, -.1, [(.28, 19.3 + rise), (.2, 19.7 + rise), (.0, 20.3 + rise)], 5)
    for a in ((2.75, 10.5) if i == 0 else (.5,)):
        f.box(S, a - .2, a + .2, 19.3, 20.5, -.3, .1, (0,))
        f.lathe(S, a, -.1, [(.22, 20.5), (.0, 21.5)], 4)
    if i == 1:
        f.box(B, 6.5, 8.2, 19.2, 21.6, -1.2, .0, (0,))
        f.box(S, 6.4, 8.3, 21.6, 21.9, -1.3, .1)
# The corner tower.
h.use(0)
L = g.length
keep = h.f
h.f = g
lights(h.bay(L / 2, L / 2 - .05, .65, .35, 8.5, 22.2, S, S, S, .6), rows + [(19.7, 21.5)])
h.pane(s.box(.3, 5.0, L - .3, 7.7), "sash", 3, 2)
w = curve(L / 2, .55, .05, 2.6, .55, 6)
g.relief(S, w.buffer(.16, join_style="mitre"), .03, .03, "none")
g.relief(D, w, .05, .05, "none")
g.relief("glass", s.box(L / 2 - .4, .5, L / 2 + .4, 2.6), .07, .07, "none")
g.box("stone", L / 2 + .28, L / 2 + .33, 1, 1.25, .07, .12, (4,))
for a, b, d in ((3.9, 4.5, .15), (8.1, 8.6, .5), (18.3, 19.3, .6), (21.8, 22.5, .6)):
    g.cornice(S, -.1, L + .1, a, b, d)
h.f = keep
h.f.cornice(S, 0, 2.5, 21.8, 22.5, .6)
for a, b in ((19.7, 21.5),):
    h.f.relief(S, s.box(0, 19, 2.45, 22.2), 0, 0, "none")
h.save()
