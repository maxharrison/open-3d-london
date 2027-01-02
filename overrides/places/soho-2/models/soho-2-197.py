from block import *


def setup(h):
    """Regions of the plan by metres along a front and behind it, and a ground floor without the upper body."""
    def reg(s0, s1, d0, d1, i=0):
        f = h.sides[i][0]
        q = lambda t, d: f.a + f.along * t - f.out * (d - .12)
        return h.plan.intersection(s.Polygon([q(s0, d0), q(s1, d0), q(s1, d1), q(s0, d1)]))

    def low(wall, head, inner, floor):
        h.slab, h.j["roofs"], H = (lambda a, b: reg(-60, 60, a, b)), [{"from_front": 0, "to": 9, "height": 0}], h.H
        h.H = head + .6
        h.body(wall, head, inner=inner, floor=floor)
        h.H = H
        h.use(0)
    return reg, low


def seg(x0, x1, h0, h1, rise, n=4):
    """An opening with a flat curved head."""
    t = np.linspace(1, -1, n + 1)
    return s.Polygon([(x0, h0), (x1, h0), *[((x0 + x1) / 2 + q * (x1 - x0) / 2, h1 - rise * q * q) for q in t]])


def shutter(h, w, wall, name, line=None, d=-.2, step=.3):
    """A closed roller door."""
    h.f.reveal(wall, w, d, 0)
    h.f.relief(name, w, d, d, "none")
    x0, y0, x1, y1 = w.bounds
    for k in range(1, int((y1 - y0) / step) if line else 0):
        h.f.relief(line, s.box(x0, y0 + k * step, x1, y0 + k * step + .04), d + .01, d + .01, "none")


B, S, K = "brick", "stone", "iron"
h = Block("197", BASE | {B: (0x94594a, 0, .9), S: (0xb3a184, 0, .8), "brick:dark": (0x6c3a31, 0, .9), "brick:low": (0x85432f, 0, .9), "brick:pale": (0xa47f78, 0, .9),
                         "sash:tile": (0xd8dcdc, 0, .5), "sash:blue": (0x2e4a70, 0, .5), "green": (0x3d6b4c, 0, .5), "iron:panel": (0x33363a, .2, .6)},
          [(3.35, 10.85, .2, 17.4)], 15.2)
h.keep = ("brick:pale",)
reg, low = setup(h)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
c, head, side = W / 2, Y(6.25), 14.0
low(B, head, "iron:panel", "iron:panel")
core = h.plan.difference(h.strips(.42))
h.prism(B, core.intersection(reg(-60, 60, -1, 3)), head, side - .3, "slate")
h.prism(B, core.intersection(reg(-60, 60, 3, 60)), head, 20.6, "slate")
k = W / 7.5                                     # the picture is wider than the plan
# The wavy gable.
half = [(3.75, 16.9), (3.05, 16.9), (2.85, 16.3), (2.3, 15.85), (1.6, 15.8), (1.05, 16.15), (.75, 16.75), (.45, 17.1), (0, 17.4)]
edge = [(c - a * k, Y(y)) for a, y in half] + [(c + a * k, Y(y)) for a, y in half[-2::-1]]
edge[0], edge[-1] = (0, edge[0][1]), (W, edge[-1][1])
r, spring = 2.05 * k, Y(12.95)
ring = lambda q, n=12: [(c + q * np.cos(t), spring + q * np.sin(t)) for t in np.linspace(0, np.pi, n + 1)]
bay = s.Polygon([(c - r, head), (c + r, head), *ring(r)])
wall = s.Polygon([(0, head), (W, head), *edge[::-1]])
f.relief(B, wall.difference(bay), 0, 0, "none")
f.relief(B, wall, -.45, 0, "all", False)
f.relief(B, wall.intersection(s.box(0, side - .3, W, 99)), -.45, -.45, "none")
t = [[f.at(a, y, -.45) for a, y in (p, q, (c, side - .5))] for p, q in zip(edge, edge[1:])]
f.m.add(B, [v if np.dot(np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0])), f.normal) < 0 else v[::-1] for v in t])
line_ = s.LineString(edge)
f.relief(S, line_.buffer(.11, cap_style="flat", join_style="mitre").intersection(s.box(0, 0, W, 99)), -.5, .12)
for a in (-3.0, 3.0):
    f.relief(S, s.Point(c + a * k, Y(15.9)).buffer(.3, quad_segs=3), 0, .1)
    f.relief(S, s.Point(c + a * k, Y(15.9)).buffer(.14, quad_segs=2), .1, .14)
    f.box(S, c + a * k - .25, c + a * k + .25, Y(15.15), Y(15.55), 0, .05)
# The tall bay: brick rings, stone blocks that fan out, and the stone frame of the windows.
D = -.22
f.reveal("brick:dark", bay, D, 0)
for a, b in ((r, r + .12), (r + .2, r + .32)):
    f.relief("brick:dark", s.Polygon([*ring(b), *ring(a)[::-1]]), .0, .03, "none")
for x0, x1 in ((c - r - .32, c - r), (c + r, c + r + .32)):
    f.box("brick:dark", x0, x1, head, spring, 0, .03, (0, 1, 4))
for a in (12, 38, 64, 90, 116, 142, 168):
    a, big = np.radians(a), a == 90
    u, v = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
    o = np.array([c, spring])
    f.relief(S, s.Polygon([o + u * (r - .1) - v * .11, o + u * (r + (.95 if big else .7)) - v * .17, o + u * (r + (.95 if big else .7)) + v * .17, o + u * (r - .1) + v * .11]), -.05, .1)
f.box(S, c - .28, c + .28, spring + r + .85, spring + r + 1.0, 0, .14)
ri = r - .32
lun = s.Polygon([(c - ri, spring + .08), (c + ri, spring + .08), *ring(ri, 10)[1:-1]])
panes, glass = [], []
w3 = (2 * r - .5) / 3
for y0, y1, y2, y3 in ((6.4, 7.15, 7.45, 7.95), (9.55, 10.65, 10.8, 11.3)):
    for j in range(3):
        x0 = c - r + .25 + j * w3 + .07
        glass += [s.box(x0, Y(y0), x0 + w3 - .14, Y(y1))]
        glass += [s.box(x0, Y(y2), x0 + w3 - .14, Y(y3))]
f.relief(S, bay.difference(s.union_all([*glass, lun])), D, D, "none")
for g in [*glass, lun]:
    f.reveal(S, g, D - .15, D)
    f.relief("glass", g, D - .15, D - .15, "none")
    x0, y0, x1, y1 = g.bounds
    f.relief("sash", g.difference(g.buffer(-.06, join_style="mitre")), D - .12, D - .12, "none")
    if y1 - y0 > .6:
        for q in ((.25, .5, .75) if g is lun else (.5,)):
            b = x0 + q * (x1 - x0)
            f.relief("sash", s.box(b - .035, y0, b + .035, y1).intersection(g), D - .11, D - .11, "none")
f.relief("sash", s.box(c - ri, spring + .55, c + ri, spring + .66).intersection(lun), D - .1, D - .1, "none")
for y0, y1 in ((8.3, 9.15), (11.5, 12.4)):
    f.relief("brick:pale", s.box(c - r + .25, Y(y0), c + r - .25, Y(y1)), D + .01, D + .01, "none")
for y in (9.35, 12.75):
    f.box(S, c - r, c + r, Y(y) - .08, Y(y) + .08, D, .05, (4,))
# The gate: a low arch between stone piers, under a stone beam.
gate = seg(c - 2.3 * k, c + 2.3 * k, 0, Y(4.85), .6, 8)
h.face("brick:low", DEEP, head, [gate])
g2 = seg(c - 2.3 * k - .3, c + 2.3 * k + .3, Y(4.0), Y(4.85) + .32, .62, 8).difference(gate)
f.relief("brick:dark", g2, .01, .01, "none")
f.box(S, 0, W, Y(5.35), Y(6.1), 0, .09)
f.box(S, 0, W, Y(6.1), Y(6.3), 0, .14)
f.relief(S, s.Polygon([(c - .15, Y(4.75)), (c + .15, Y(4.75)), (c + .22, Y(5.6)), (c - .22, Y(5.6))]), 0, .14)
for x0, x1 in ((0, .55), (W - .55, W)):
    f.box(S, x0, x1, DEEP, Y(6.3), 0, .11, (0, 4))
    f.box(S, x0, x1, Y(6.3), Y(6.6), -.05, .15)
    f.box(S, x0, x1, 0, .4, .11, .14, (0, 4))
for x0, x1 in ((.55, c - 2.3 * k), (c + 2.3 * k, W - .55)):
    f.relief("green", s.box(x0, Y(1.65), x1, Y(1.85)), .01, .01, "none")
G = -.35
f.reveal("brick:low", gate, G, 0)
f.relief(K, gate, G, G, "none")
y = Y(2.6)
fan = gate.buffer(-.1, join_style="mitre").intersection(s.box(0, Y(3.35), 99, 99))
mid = s.box(c - .42, Y(3.35), c + .42, 99)
for p in (*s.get_parts(fan.difference(mid.buffer(.12, join_style="mitre"))),):
    f.relief("glass", p.buffer(-.06, join_style="mitre"), G + .02, G + .02, "none")
f.relief("iron:panel", fan.intersection(mid), G + .02, G + .02, "none")
for x0, x1, y0, y1 in ((c - .54, c - .42, Y(3.35), Y(4.75)), (c + .42, c + .54, Y(3.35), Y(4.75)), (gate.bounds[0] + .05, c - .54, Y(3.25), Y(3.35)), (c + .54, gate.bounds[2] - .05, Y(3.25), Y(3.35))):
    f.relief("sash:tile", s.box(x0, y0, x1, y1), G + .03, G + .03, "none")
    n = int(max(x1 - x0, y1 - y0) / .22)
    for q in range(n):
        a = (q + .25) / n
        b = s.box(x0, y0 + a * (y1 - y0), x1, y0 + (a + .5 / n) * (y1 - y0)) if y1 - y0 > x1 - x0 else s.box(x0 + a * (x1 - x0), y0, x0 + (a + .5 / n) * (x1 - x0), y1)
        f.relief("sash:blue", b, G + .035, G + .035, "none")
f.relief("sash:tile", s.Point(c, Y(2.95)).buffer(.14, quad_segs=3), G, G + .04)
x0, x1 = gate.bounds[0], gate.bounds[2]
f.box("iron:panel", x0, x1, y - .05, y + .05, G, G + .07, (4,))
for q in range(4):
    a, b = x0 + q * (x1 - x0) / 4, x0 + (q + 1) * (x1 - x0) / 4
    p = s.box(a + .06, .1, b - .06, y - .1)
    f.relief("iron:panel", p.difference(p.buffer(-.05, join_style="mitre")), G, G + .04)
f.box("sash:tile", c + .1, c + .14, .8, 1.5, G, G + .08, (4,))
f.box(S, c + .7, c + 1.1, 1.0, 1.7, G, G + .05, (4,))
h.save()
