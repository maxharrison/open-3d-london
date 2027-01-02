from block import *


class Big(Block):
    """A long house: sizes are in metres, and the windows are cheap."""
    def slab(self, d0, d1, a=-90, b=90):
        f = self.sides[0][0] if hasattr(self, "sides") else self.f
        q = lambda t, d: f.a + f.along * t - f.out * (d - IN)
        return self.plan.intersection(s.Polygon([q(a, d0), q(b, d0), q(b, d1), q(a, d1)]))

    def part(self, wall, y, d0=-1, d1=90, a=-90, b=90, roof="slate", y0=DEEP):
        self.prism(wall, self.slab(d0, d1, a, b).difference(self.strips(.42)), y0, y, roof)

    def pane(self, w, wall, cols=2, rows=(.5, .5), d=-.14, sill=None, wood="sash", glass="glass", e=.06, b=.045):
        """A board in the colour of the frame, with the panes laid on it."""
        f, (x0, y0, x1, y1) = self.f, w.bounds
        self.edge(wall, w, d, 0, not sill)
        f.relief(wood, w, d, d, "none")
        inner, y = w.buffer(-e, join_style="mitre"), y0
        for r in rows:
            top = y + r * (y1 - y0)
            if y > y0:
                f.relief(wood, s.box(x0, y - b / 2, x1, y + b / 2).intersection(w), d + .045, d + .045, "none")
            y = top
        for k in range(cols):
            c = s.box(x0 + (x1 - x0) * k / cols + b / 2, y0, x0 + (x1 - x0) * (k + 1) / cols - b / 2, y1)
            f.relief(glass, c.intersection(inner), d + .025, d + .025, "none")
        if sill:
            f.box(sill, x0 - .08, x1 + .08, y0 - .1, y0, d, .08, (0, 3, 4, 5))

    def mould(self, name, x0, x1, h0, h1, out):
        t = h1 - h0
        self.f.sweep(name, [(0, h0), (out * .35, h0 + .25 * t), (out * .35, h0 + .5 * t), (out, h0 + .65 * t), (out, h1)], x0, x1)

    def edge(self, name, w, d0, d1, low=True):
        """The sides of an opening. Where a sill covers the lower side, it is left out."""
        f, c = self.f, np.asarray(s.geometry.polygon.orient(w, -1).exterior.coords)
        y = w.bounds[1]
        for p, q in zip(c, c[1:]):
            if low or p[1] > y + .01 or q[1] > y + .01:
                a, b, e, g = f.map(p[None], d0)[0], f.map(q[None], d0)[0], f.map(q[None], d1)[0], f.map(p[None], d1)[0]
                v = np.array([[a, b, e], [a, e, g]])
                f.m.add(name, v[:, ::-1] if f.flip else v)

    def leaf(self, w, wall, name, light=.5, d=-.15, pane="glass"):
        """A door with a tall pane and a light above it."""
        x0, y0, x1, y1 = w.bounds
        self.edge(wall, w, d, 0, False)
        self.flat(name, x0, x1, y0, y1, d)
        if light:
            self.flat("glass", x0 + .07, x1 - .07, y1 - light, y1 - .07, d + .025)
        self.flat(pane, x0 + .14, x1 - .14, y0 + .5, y1 - light - .14, d + .025)

    def cafe(self, c, d, seat="wood"):
        f = self.f
        f.box(seat, c - .32, c + .32, .7, .76, d - .3, d + .3, (0, 3, 4, 5))
        self.flat("iron", c - .03, c + .03, .04, .7, d)
        for q in (-.55, .55):
            f.box(seat, c + q - .17, c + q + .17, .04, .48, d - .17, d + .17, (0, 3, 4, 5))
            self.flat(seat, c + q - .17, c + q + .17, .48, .95, d - .17)

    def flat(self, name, x0, x1, y0, y1, d):
        self.f.relief(name, s.box(x0, y0, x1, y1), d, d, "none")

    def trim(self, name, x0, x1, y0, y1, out, ends=True, d=0):
        self.f.box(name, x0, x1, y0, y1, d, d + out, (4,) if ends else (3, 4, 5))

    def rail(self, name, x0, x1, y0, y1, d=.22, pitch=.25):
        for y in (y0 + .12, y1 - .14):
            self.flat(name, x0, x1, y, y + .05, d)
        n = round((x1 - x0) / pitch)
        for k in range(n):
            c = x0 + (k + .5) * (x1 - x0) / n
            self.flat(name, c - .018, c + .018, y0, y1, d)

    def dormer(self, c, w, y0, y1, d1, d0, skin="slate", cols=2, wood="sash"):
        f = self.f
        f.box(skin, c - w / 2, c + w / 2, y0, y1, d0, d1, (0, 4))
        self.flat(wood, c - w / 2 + .1, c + w / 2 - .1, y0 + .1, y1 - .14, d1 + .02)
        g = (w - .3) / cols
        for k in range(cols):
            self.flat("glass", c - w / 2 + .17 + k * g, c - w / 2 + .11 + (k + 1) * g, y0 + .2, y1 - .22, d1 + .045)


def arch(c, half, h0, h1, rise=None, n=6):
    rise, t = rise or half, np.linspace(0, np.pi, n + 1)
    return s.Polygon([(c - half, h0), (c + half, h0), *zip(c + half * np.cos(t), h1 - rise + rise * np.sin(t))])


def rect(c, w, y0, y1):
    return s.box(c - w / 2, y0, c + w / 2, y1)


V = (0, 1, 1, 0)


C, D, K, IN2, TQ = "stone", "stone:dark", "iron", "stucco:in", "sash:mint"
h = Big("129", BASE | {C: (0x7d5948, 0, .85), D: (0x5d4137, 0, .85), IN2: (0xdccbae, 0, .8), TQ: (0x9cc4b8, 0, .7), "wood": (0x7a5232, 0, .7), "lamp": (0xffc870, 0, .4), "green": (0x3f6238, 0, .9)}, [V, V], 15.7)
H, head = 15.7, 4.25
h.plan = h.plan.simplify(.5)
h.body(C, head, inner=IN2, floor="wood", cap=3)
# The steep roof behind both streets, with its corner.
top = h.slab(0, 16).difference(h.strips(4.7))
h.prism("slate", top, 15, 22.1)
(fa, _), (fb, _) = h.sides


def corner(d):
    n = np.array([fa.along, -fb.along]).T
    t = np.linalg.solve(n, fb.a + fb.out * d - fa.a - fa.out * d)
    return fa.a + fa.along * t[0] + fa.out * d


up = lambda q, y: np.array([q[0], y, -q[1]])
p, q = up(corner(-.5), 15.4), up(corner(-4.7), 22.1)
for ring in ([fa.at(.1, 15.4, -.5), p, q, fa.at(.1, 22.1, -4.7)], [p, fb.at(13.3, 15.4, -.5), fb.at(13.3, 22.1, -4.7), q]):
    t = [np.array([ring[0], ring[1], ring[2]]), np.array([ring[0], ring[2], ring[3]])]
    h.m.add("slate", [v if np.cross(v[1] - v[0], v[2] - v[0])[1] > 0 else v[::-1] for v in t])
for f, at in ((fa, .1), (fb, 13.3)):
    v = np.array([f.at(at, 15.4, -.5), f.at(at, 22.1, -4.7), f.at(at, 15.4, -4.7)])
    out = f.at(-1, 0, 0) - f.at(0, 0, 0) if f is fa else f.at(1, 0, 0) - f.at(0, 0, 0)
    h.m.add("slate", [v if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), out) > 0 else v[::-1]])


def bay(c):
    """One arched recess through three floors, with glass behind bars of white wood."""
    f, r = h.f, 1.1
    w = arch(c, r, 4.6, 13.35, r, 5)
    h.edge(D, w, -.35, 0, False)
    f.relief("glass", w, -.35, -.35, "none")
    for y0, y1 in ((4.6, 6.95), (7.9, 10.2), (11.15, 13.3)):
        y = y0 + .67 * (y1 - y0) if y1 < 13 else 12.3
        h.flat("sash", c - r, c + r, y, y + .1, -.305)
    for x in (-r / 3, r / 3):
        h.flat("sash", c + x - .06, c + x + .06, 4.6, 13.2, -.31)
    for y in (6.95, 10.2):
        h.flat(D, c - r, c + r, y, y + .95, -.28)
    f.relief(D, arch(c, r + .3, 12.25, 13.65, r + .3, 5).difference(arch(c, r + .16, 12.25, 13.51, r + .16, 5)), .02, .02, "none")
    return w


def street(bays, holes, more=()):
    f, W = h.f, h.W
    wins = [bay(c) for c in bays]
    h.face(C, DEEP, H - .1, wins + holes + list(more))
    for w in more:
        h.pane(w, C, 2, (.6, .4), -.35, D)
    h.mould(D, 0, W, 4.25, 4.6, .22)
    h.mould(D, 0, W, 14.3, H, .75)
    f.box("slate", 0, W, H - .01, H, -.7, .1, (0, 2, 3, 4, 5))


def pier(a, b):
    h.f.box(C, a, b, 0, 4.0, 0, .14, (0, 1, 4))


def shop(w, n, frame, rows=2):
    x0, y0, x1, y1 = w.bounds
    h.shopwin(w, frame, n, frame)
    h.flat(frame, x0, x1, 2.95, 3.05, -.13)


h.use(0)
f, W = h.f, h.W
x = lambda p: (p - 115) * W / 1775
bays = [2.45 + 3.15 * k + .78 * (k // 3) for k in range(12)]
tor, black, rud, emp = s.box(.9, .85, x(368), 3.3), s.box(x(726), .6, x(966), 3.6), s.box(x(1182), .2, x(1424), 3.65), s.box(x(1634), .5, x(1862), 3.6)
d1, d2, d3, d4 = s.box(x(424), .05, x(508), 3.6), s.box(x(588), .05, x(688), 3.6), s.box(x(1038), .05, x(1140), 3.65), s.box(x(1512), .05, x(1595), 2.9)
street(bays, [tor, black, rud, emp, d1, d2, d3, d4])
for a, b in ((0, 30), (372, 420), (512, 582), (692, 722), (972, 1034), (1146, 1178), (1430, 1505), (1600, 1630), (1870, 1890)):
    pier(0 if a == 0 else x(a), .7 if a == 0 else min(x(b), W))
shop(tor, 2, TQ)
shop(black, 3, K)
shop(rud, 3, "sash")
shop(emp, 3, K)
for d in (d1, d2):
    h.leaf(d, D, K, .9, -.4, "glass")
h.leaf(d3, "sash", "sash", .7, -.2, "glass")
f.reveal(D, d4, -.5, 0)
h.flat(K, *d4.bounds[::2], .05, 2.9, -.5)
h.trim(TQ, .75, x(370), 3.4, 4.2, .12)
h.trim(K, x(422), x(510), 3.65, 4.2, .08)
h.trim(K, x(585), x(690), 3.65, 4.2, .08)
h.trim(K, x(723), x(970), 3.65, 4.2, .1)
h.trim("sash", x(1036), x(1142), 3.7, 4.2, .1)
h.trim("sash", x(1179), x(1427), 3.7, 4.2, .1)
h.sign("RUDY'S", x(1345), x(1420), 3.78, 4.12, .105, K, .18)
h.trim(TQ, x(1632), x(1868), 3.65, 4.2, .1)
h.trim("sash", x(1506), x(1600), 3.45, 4.1, .12)
for c in bays:
    h.dormer(c, 1.7, 15.6, 17.0, -.7, -1.7, cols=1)
for c in [(a + b) / 2 for a, b in zip(bays, bays[1:])][:10:3]:
    h.dormer(c, 1.5, 17.5, 18.8, -1.9, -2.9, cols=1)
f.box("sash", 1.2, 5.6, .04, 1.05, -1.9, -1.4, (0, 3, 4, 5))
h.goods(x(740), x(950), (1.5,), ("lamp", "wood", "green"), 5)
for c in (x(1230), x(1360), x(840)):
    h.cafe(c, -1.0)
# Meard Street.
h.use(1)
f, W = h.f, h.W
x = lambda p: (p - 275) * W / 900
bays = [2.0 + 3.05 * k for k in range(6)]
g1, g2, g3, g4 = s.box(x(317), .5, x(377), 3.5), s.box(x(414), .5, x(606), 3.5), s.box(x(642), .25, x(790), 3.15), s.box(x(908), .25, x(1108), 3.0)
dd = s.box(x(794), 0, x(866), 2.7)
street(bays, [g1, g2, g3, g4, dd], [rect(20.2, .95, a, b) for a, b in ((4.9, 6.3), (8.1, 9.7), (11.5, 13.0))])
for a, b in ((276, 312), (380, 411), (609, 638), (871, 904), (1112, 1160)):
    pier(max(x(a), 0), x(b))
shop(g1, 1, K)
shop(g2, 2, K)
h.shopwin(g3, "sash", 5, "sash")
h.shopwin(g4, "sash", 6, "sash")
h.leaf(dd, "sash", "sash", 0, -.16, "glass")
h.flat("sash", x(794), x(866), 2.7, 3.2, .03)
h.trim(TQ, x(414), x(606), 3.6, 4.2, .1)
h.trim("sash", x(640), x(1110), 3.3, 4.2, .1)
h.sign("RUDY'S", x(655), x(730), 3.5, 4.0, .105, K, .18)
for c in (x(715), x(1000)):
    h.cafe(c, -1.0)
for c in bays[1:4]:
    h.dormer(c, 1.7, 15.6, 17.0, -.7, -1.7, cols=1)
o = h.j["origin"]
h.f = g = Front(h.m, (529607.97 - o[0], 180999.02 - o[1]), (529609.22 - o[0], 180998.83 - o[1]), inside=h.mid)
for a, b in ((5.0, 6.8), (8.1, 9.9), (11.4, 13.0)):
    h.flat("sash", .2, g.length - .2, a, b, .02)
    for k in (0, 1):
        h.flat("glass", .27, g.length - .27, a + .07 + k * (b - a) / 2, a - .07 + (k + 1) * (b - a) / 2 + .04, .045)
h.save()
