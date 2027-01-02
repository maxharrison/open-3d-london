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


B, R, N, IN2 = "brick", "brick:red", "sash:navy", "stucco:in"
h = Big("107", BASE | {B: (0x6f5841, 0, .9), R: (0x7f4638, 0, .9), N: (0x2b4560, 0, .6), IN2: (0xd9c3a0, 0, .8), "wood": (0x6e4428, 0, .7), "gold": (0xd9b070, .2, .5), "lamp": (0xffc870, 0, .4), "green": (0x42603a, 0, .9)}, [V], 15.5)
H, head = 15.5, 4.6
h.body(B, head, inner=IN2, floor="wood")
f, W = h.f, h.W
x = lambda p: (p - 180) / 588 * W
L, Q = [x(p) for p in (231, 290, 352, 417)], [x(p) for p in (523, 603, 687)]
ups = []
for cs, w in ((L, .88), (Q, 1.08)):
    for c in cs:
        ups += [arch(c, w / 2, 5.15, 7.25, .22, 4), rect(c, w, 8.3, 10.35), rect(c, w, 11.5, 13.15)]
d1, w1, w0 = s.box(x(385), .1, x(438), 3.1), s.box(x(325), .55, x(380), 3.1), s.box(x(190), .55, x(320), 3.1)
w2, d2 = s.box(x(480), .65, x(682), 3.1), s.box(x(694), .08, x(742), 2.75)
h.face(B, DEEP, H, ups + [d1, w1, w0, w2, d2])
for w in ups:
    f.relief(R, w.buffer(.2, join_style="mitre").difference(w), .012, .012, "none")
    h.pane(w, "sash", 2, (.5, .5), -.06, "sash", e=.1)
for a, b in ((0, x(206)), (x(450), x(474)), (x(736), W)):
    h.trim(R, a, b, 4.9, H - 1.3, .1)
    h.trim(R, a, b, 10.9, 11.15, .15)
h.mould("slate", 0, W, H - 1.35, H, .55)
f.row("slate", .1, W - .1, 1.0, .16, H - 1.05, H - .7, 0, .3)
f.box("slate", 0, W, H - .01, H, -.6, .05, (0, 2, 3, 4, 5))
for c in (x(462), W - .2):
    f.box(R, c - .18, c + .18, H - 1.4, H + .75, -2.5, .2, (0,))
    f.box("stone", c - .22, c + .22, H + .75, H + .85, -2.55, .25)
for c in (x(447), x(478)):
    h.trim("iron", c - .05, c + .05, 4.9, H - 1.3, .1)
# The two shopfronts of one restaurant.
h.face(N, 0, head, [d1, w1, w0, w2, d2], .02)
for a, b, t in ((0, x(452), 4.75), (x(472), W, 5.0)):
    h.trim(N, a, b, 3.75, t - .2, .1)
    h.mould(N, a, b, t - .2, t + .05, .22)
for a, b in ((0, x(188)), (x(450), x(478)), (x(744), W)):
    h.trim(N, a, b, 0, 4.9, .2)
h.shopwin(w0, N, 4, N)
h.shopwin(w1, N, 2, N)
h.shopwin(w2, N, 5, N)
h.leaf(d1, N, N, .45, -.4, "glass")
h.leaf(d2, N, "iron", .4, -.2, "slate")
h.awning(N, .05, x(448), 3.72, 2.95, 1.25, .2)
h.awning(N, x(480), W - .1, 3.72, 2.95, 1.25, .2)
for a, b in ((.05, x(448)), (x(480), W - .1)):
    n = round((b - a) / .3)
    for k in range(1, n):
        c = a + k * (b - a) / n
        q = [f.at(c - .025, 3.726, .02), f.at(c - .025, 2.956, 1.25), f.at(c + .025, 2.956, 1.25), f.at(c + .025, 3.726, .02)]
        h.m.add("sash", [t if np.cross(t[1] - t[0], t[2] - t[0])[1] > 0 else t[::-1] for t in (np.array(q[:3]), np.array([q[0], q[2], q[3]]))])
h.sign("COTE", x(237), x(302), 4.0, 4.42, .105, "gold", .2)
h.sign("BRASSERIE", x(308), x(425), 4.05, 4.3, .105, "gold", .17)
for c in (x(385) - .2, x(462)):
    h.trim("gold", c - .15, c + .15, 1.5, 2.1, .03, True, .2)
for k in range(4):
    h.cafe(1.3 + 3.1 * k, -1.0)
h.counter(5, 10.5, "wood", N)
h.goods(1.5, 11.5, (1.9,), ("gold", "sash", "green"), 9)
h.lights(.8, W - .8, 2.7, -.9, 7)
h.chimneys(B, H - .2)
h.save()
