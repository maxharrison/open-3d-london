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


B, S, K, IN2 = "brick", "stone", "iron", "stucco:in"
h = Block("143", BASE | {B: (0x76453a, 0, .9), S: (0xd9d2c2, 0, .8), IN2: (0xe6dcc8, 0, .9), "brick:dark": (0x66301f, 0, .9), "sash:cream": (0xd6cdb0, 0, .6),
                         "sash:grey": (0x7d8894, 0, .6), "wood": (0x6b4630, 0, .7), },
          [(4.6, 28.06, .3, 12.6)], 13.2)
reg, low = setup(h)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
roofs, head = h.j["roofs"], 4.3
low(B, head, IN2, "wood")
core = h.plan.difference(h.strips(.42))
for k, r in enumerate(roofs):
    a, b = r["from_front"], 60 if r is roofs[-1] else r["to"]
    if k == 0:
        h.prism(B, core.intersection(reg(-60, 60, -1, b)), head, H - .3, "slate")
        h.prism("slate", core.intersection(reg(-60, 60, 2.2, b)), H - .3, 15.6)
    else:
        h.prism(B, core.intersection(reg(-60, 60, a, b)), head, r["height"], "slate")
# The slope that carries the dormers.
q = f.at
f.m.hexa("slate", [q(0, H - .35, -.5), q(W, H - .35, -.5), q(W, H - .35, -2.3), q(0, H - .35, -2.3), q(0, 15.6, -2.0), q(W, 15.6, -2.0), q(W, 15.6, -2.3), q(0, 15.6, -2.3)])
cs = [X(c) for c in (7.05, 10.05, 13.1, 16.25, 19.5, 22.75, 26.05)]
half, spring = 1.1, 2.85
curve = lambda c, r, n=10: [(c + r * np.cos(t), spring + r * np.sin(t)) for t in np.linspace(0, np.pi, n + 1)]
arches = [s.Polygon([(c - half, 0), (c + half, 0), *curve(c, half, 8)]) for c in cs]
R = lambda a, b, y0, y1: s.box(X(a), Y(y0), X(b), Y(y1))
first = [(R(a, b, 5.15, 7.75), n) for a, b, n in ((6.2, 8, 2), (9.15, 10.95, 2), (12.1, 13.95, 2), (15.25, 17.1, 2), (18.8, 21.6, 3), (24.1, 27, 3))]
second = [(R(a, b, 8.95, 10.85), 2) for a, b in ((6.2, 8), (9.15, 10.95), (12.1, 13.95), (15.25, 17.1), (18.4, 20.3), (21.6, 23.5), (24.8, 26.8))]
h.face(B, DEEP, H, arches + [w for w, _ in first + second])
for w, n in first + second:
    x0, y0, x1, y1 = w.bounds
    f.relief(S, w.buffer(.06, join_style="mitre").difference(w.buffer(-.13, join_style="mitre")), .02, .02, "none")
    f.reveal(S, w.buffer(-.13, join_style="mitre"), -.18, .02)
    f.relief("glass", w, -.18, -.18, "none")
    for k in range(1, n):
        c = x0 + k * (x1 - x0) / n
        f.box(S, c - .07, c + .07, y0 + .1, y1 - .1, -.18, .02, (0, 1, 4))
    m = y0 + (y1 - y0) * .56
    f.box(S, x0 + .1, x1 - .1, m - .06, m + .06, -.18, .03, (3, 4, 5))
    for k in range(n):
        c = x0 + (k + .5) * (x1 - x0) / n
        f.relief("sash:grey", s.box(c - .012, y0 + .13, c + .012, y1 - .13), -.17, -.17, "none")
    for y in (y0 * .7 + m * .3, y0 * .35 + m * .65, (m + y1) / 2):
        f.relief("sash:grey", s.box(x0 + .13, y - .012, x1 - .13, y + .012), -.17, -.17, "none")
D = -.42
for i, (c, w) in enumerate(zip(cs, arches)):
    f.reveal("brick:dark", w, D, 0)
    f.relief(S, s.Polygon([*curve(c, 1.5, 8), *curve(c, 1.36, 8)[::-1]]), .03, .03, "none")
    f.box(S, c - .13, c + .13, spring + 1.02, Y(4.25), 0, .14)
    door = i in (2, 3)
    wood = ("sash:cream" if i == 2 else "sash:grey") if door else "sash"
    low_ = .05 if door else .95
    pane = w.intersection(s.box(0, low_, 99, 99))
    f.relief("clear" if i < 2 else "glass", pane, D, D, "none")
    f.box(wood, c - half, c + half, spring - .15, spring, D, D + .1, (4,))
    for k in (-.45, 0, .45):
        f.box(wood, c + k * 1.1 - .02, c + k * 1.1 + .02, spring, spring + (1 - (k * 1.1 / half) ** 2) ** .5 * half - .05, D, D + .04, (0, 1, 3, 4, 5))
    f.relief(wood, s.box(c - .95, spring + .42, c + .95, spring + .46), D + .04, D + .04, "none")
    if door:
        f.relief(wood, s.box(c - half, 0, c + half, 1.55), D + .03, D + .03, "none")
        for k in (-half, -.72, 0, .66, 1.04):
            f.box(wood, c + k, c + k + .08, 0, spring, D, D + .07, (0, 1, 4))
        f.relief(wood, s.box(c - half, 2.05, c + half, 2.11), D + .05, D + .05, "none")
        for k in (-.58, .12):
            p = s.box(c + k, .25, c + k + .48, 1.35)
            f.relief("sash", p.difference(p.buffer(-.04, join_style="mitre")), D + .04, D + .04, "none")
        f.box(K, c - .05, c + .09, 1.3, 1.5, D + .07, D + .1, (4,))
    else:
        for k in (-.45, .45):
            f.box(wood, c + k - .03, c + k + .03, low_, spring, D, D + .06, (0, 1, 4))
        f.box(S, c - half, c + half, low_ - .12, low_, D, .05, (4,))
        f.relief(K, s.box(c - half, 0, c + half, low_ - .12), D + .1, D + .1, "none")
# Piers: a white plinth and a small cornice at the spring of the arches.
edge = [0, *[v for c in cs for v in (c - half, c + half)], W]
for a, b in zip(edge[::2], edge[1::2]):
    if b - a > .05:
        f.box(S, a, b, DEEP, .6, 0, .1, (0, 4))
        f.box(S, a, b, spring - .2, spring, 0, .09, (4,))
f.box(S, 0, W, Y(4.28), Y(4.45), 0, .12)
f.box(S, 0, W, Y(11), Y(11.4), 0, .06)
for k in range(45):
    c = (k + .5) * W / 45
    f.box(S, c - .12, c + .12, Y(11.8), Y(12.05), 0, .3, (1, 3, 4, 5))
f.cornice(S, 0, W, Y(11.4), H, .5, ends=True)
f.box(S, 0, W, H - .02, H + .05, -.5, .5, (0, 4))
for c, wide in ((10.2, 1.05), (16.15, 1.05), (22.3, 1.05)):
    c, y0, y1 = X(c), H - .1, 15.0
    lights = [s.box(c + k - .24, y0 + .35, c + k + .24, y1 - .2) for k in (-.58, 0, .58)]
    f.relief(S, s.box(c - wide, y0, c + wide, y1).difference(s.union_all(lights)), -.35, -.35, "none")
    for w in lights:
        f.relief("glass", w, -.5, -.5, "none")
    f.box("slate" if c < X(12) else B, c - wide, c + wide, y0, y1, -2.2, -.35, (0, 2))
    f.gable(S, c - wide - .15, c + wide + .15, y1, .5, -2.2, -.2, True)
    f.box(S, c - wide - .2, c + wide + .2, y1 - .1, y1 + .03, -2.2, -.15)
f.box("sash", X(5.2), X(5.9), Y(4.7), Y(5.05), 0, .03)
c = h.j["chimneys"][0]
f.box(B, W - .9, W, 15, c["top"], -c["to"], -c["from_front"], (0,))
# The piano shop: dark pianos in a light room.
for i in (0, 1):
    for k in (-.5, .5):
        x0 = cs[i] + k
        f.box(K, x0 - .4, x0 + .4, .6, 1.25, -1.7, -1.2, (4,))
        f.box("wood", x0 - .25, x0 + .25, .04, .5, -1.0, -.75, (0, 4))
    h.lights(cs[i] - 1, cs[i] + 1, 3.3, -1.2, 2, "sash")
h.save()
