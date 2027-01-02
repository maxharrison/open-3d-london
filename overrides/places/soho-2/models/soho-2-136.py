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


T, K, IN2 = "sash:tile", "iron", "stucco:in"
h = Block("136", BASE | {T: (0x72ab90, .1, .25), "sash:deep": (0x4c8a6e, .1, .25), "stone": (0x56595b, 0, .8), IN2: (0xd6d8d4, 0, .9), "brick": (0x8c8378, 0, .9),
                         "wood:red": (0xc4543c, 0, .7), "wood": (0x80603f, 0, .7)},
          [(1.7, 23.5, 0, 13.3)], 9.3)
reg, low = setup(h)
f, W, H = h.f, h.W, h.H
roofs = h.j["roofs"]
head = 2.75
low("brick", head, IN2, "stone")
core = h.plan.difference(h.strips(.42))
for r in roofs:
    h.prism("brick", core.intersection(reg(-60, 60, r["from_front"] - (1 if r is roofs[0] else 0), 60 if r is roofs[-1] else r["to"])), head, r["height"] - (.3 if r is roofs[0] else 0), "slate")
pier = 1.15
bay = (W - 5 * pier) / 4


def soft(c, half, h0, spring, rise, n=10):
    """An opening with a low arch and round shoulders, always with the same number of points."""
    t = np.linspace(0, np.pi, n + 1)
    p = lambda v, e: np.sign(v) * abs(v) ** e
    return [(c - half, h0), (c + half, h0), *[(c + half * p(np.cos(a), .45), spring + rise * p(np.sin(a), .55)) for a in t]]


def splay(a, b, d0, d1, name):
    """The curved tiles between the face and the window."""
    for i in range(1, len(a) - 1 + 1):
        j = (i + 1) % len(a)
        p, q, r, t = f.at(*a[i], d1), f.at(*a[j], d1), f.at(*b[j], d0), f.at(*b[i], d0)
        mid = f.at(sum(x for x, _ in a) / len(a), (a[0][1] + a[4][1]) / 2, (d0 + d1) / 2)
        tri = [[p, q, r], [p, r, t]]
        f.m.add(name, [v if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), mid - v[0]) > 0 else v[::-1] for v in tri])


holes, rows = [], ((.03, 2.0, .6), (3.05, 5.0, .75), (6.2, 8.1, .75))
for k in range(4):
    c = pier + bay / 2 + k * (bay + pier)
    for j, (h0, sp, rise) in enumerate(rows):
        big, small = soft(c, bay / 2 + .22, h0 - (.12 if j else 0), sp + .05, rise + .15), soft(c, bay / 2 - .05, h0, sp, rise - (.12 if j else .2))
        holes.append(s.Polygon(big))
        splay(big, small, -.34, 0, T)
        if j:
            f.relief("sash:deep", s.Polygon([big[0], big[1], small[1], small[0]]), -.1, -.1, "none")
            f.box("sash:deep", c - bay / 2 - .2, c + bay / 2 + .2, h0 - .12, h0, -.34, -.02, (0, 4))
        w = s.Polygon(small)
        x0, y0, x1, y1 = w.bounds
        glass = "glass" if j else "clear"
        f.relief(glass, w, -.34, -.34, "none")
        f.relief(K, w.difference(w.buffer(-.07, join_style="mitre")), -.34, -.29, "none")
        for q in ((.25, .68) if j else (.28, .7)):
            f.box(K, x0 + (x1 - x0) * q - .03, x0 + (x1 - x0) * q + .03, y0, y1 - .1, -.34, -.28, (0, 1, 4))
        for q in ((.18, .36) if j else ()):
            f.relief(K, s.box(x0, y0 + (y1 - y0) * q, x1, y0 + (y1 - y0) * q + .05), -.29, -.29, "none")
        if not j:
            f.box(K, x0, x1, y1 - .22, y1 - .02, -.34, -.26, (0, 4))
h.face(T, DEEP, H, holes)
for k in range(5):
    x0 = k * (bay + pier)
    a, b = x0 + (.0 if k == 0 else .24), x0 + pier - (.0 if k == 4 else .24)
    f.box("stone", a - (.02 if k else 0), b + (.02 if k < 4 else 0), DEEP, .5, 0, .05)
    for y in (1.15, 1.8, 2.75, 3.4, 4.05, 4.7, 5.9, 6.55, 7.2, 7.85):
        f.relief("sash:deep", s.box(a, y, b, y + .03), .005, .005, "none")
    f.relief("sash:deep", s.box(x0 + pier / 2 - .012, .5, x0 + pier / 2 + .012, H), .006, .006, "none")
for k in range(4):
    c = pier + bay / 2 + k * (bay + pier)
    for y in (2.8, 5.95):
        for q in (-.3, 0, .3):
            f.relief("sash:deep", s.box(c + q * bay - .012, y - .08, c + q * bay + .012, y + .12), .006, .006, "none")
h.parapet(T, H, T)
# Inside: curtains, the entrance, two sofas with round lamps, and an office.
c = [pier + bay / 2 + k * (bay + pier) for k in range(4)]
for k in range(3):
    f.box("sash", c[0] - 1.5 + k * 1.1, c[0] - .8 + k * 1.1, .05, 2.3, -.6, -.55, (0, 1, 4))
f.box(K, c[1] - bay / 2, c[1] - .75, .04, 2.4, -1.5, -.4, (0, 4))
for q in (.28, .36):
    f.box("sash", c[1] + q, c[1] + q + .03, .7, 1.7, -.3, -.24, (0, 1, 4))
for q, t in ((-1.1, 1), (1.1, -1)):
    f.box("sash:deep", c[2] + q - .45, c[2] + q + .45, .2, .5, -1.7, -.8, (0, 4))
    f.box("sash:deep", c[2] + q - .45 * t - .1, c[2] + q - .45 * t + .1, .2, .95, -1.7, -.8, (0, 4))
    f.box("wood:red", c[2] + q - .35, c[2] + q + .35, .5, .6, -1.65, -.85, (0, 4))
h.table(c[2], -1.3)
for k in range(5):
    f.bump("sash", c[2] - 1.3 + k * .65, 1.95, .12, -1.0, .1, 5)
h.counter(c[3] - 1.2, c[3] + 1.2, "sash", "wood")
h.save()
