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


B, C, K, IN2 = "brick", "stone", "iron", "stucco:in"
h = Big("127", BASE | {B: (0x85483a, 0, .9), C: (0xbfb49c, 0, .85), "stone:dark": (0xa89d86, 0, .85), IN2: (0xdccbb0, 0, .8), "wood": (0x8a5c36, 0, .7), "teal": (0x3c7f80, 0, .7), "lamp": (0xffd08a, 0, .4), "sash:white": (0xf4f4f0, 0, .6)}, [V], 15.6)
H, head = 15.6, 4.4
h.j["roofs"] = [{"from_front": 0, "to": 4, "height": 18.1}, {"from_front": 4, "to": 60, "height": 22.7}]
h.body(B, head, inner=IN2, floor="wood")
f, W = h.f, h.W
x = lambda p: (p - 135) / 895 * W
M = x(601)
rows = [(5.0, 6.95), (8.35, 10.35), (11.8, 13.85)]
red = [s.box(x(a), y0, x(b), y1) for y0, y1 in rows for a, b in ((209, 253), (347, 395), (435, 487), (522, 576))]
sto = [s.box(x(a), y0, x(b), y1 + .15) for y0, y1 in rows for a, b in ((655, 727), (761, 836), (874, 949))]
door, w1, w2 = s.box(x(180), .05, x(275), 3.55), s.box(x(342), .05, x(600), 3.65), s.box(x(650), .05, x(955), 3.65)
h.face(B, 4.6, H, red, 0, 0, M)
h.face(C, 4.6, H, sto, .04, M, W)
h.face(C, DEEP, 4.6, [door, w1, w2], .04)
for w in red:
    h.pane(w, B, 2, (.5, .25, .25), -.3, C, K)
for w in sto:
    h.pane(w, C, 3, (.6, .4), -.22, None, K)
for y in (7.15, 10.6):
    h.trim(C, 0, M, y, y + .2, .08)
    h.trim(C, 0, M, y + .2, y + .38, .13)
h.trim(B, x(280), x(316), 4.9, H - 1.3, .1)
# Stone half: pilasters, sunk panels and bands.
for a, b in ((601, 645), (970, 1030)):
    h.trim(C, x(a), min(x(b), W), 4.9, H - 1.0, .14, True, .04)
    h.trim(C, x(a) - .03, min(x(b + 5), W), 4.9, 5.25, .18, True, .04)
    f.relief("stone:dark", s.box(x(a) + .18, 5.5, min(x(b), W) - .18, H - 1.4).difference(s.box(x(a) + .23, 5.55, min(x(b), W) - .23, H - 1.45)), .185, .185, "none")
for y in (7.25, 10.65):
    h.trim(C, x(648), x(967), y, y + .18, .08, True, .04)
    h.trim(C, x(648), x(967), y + .9, y + 1.03, .08, True, .04)
    for a, b in ((655, 727), (761, 836), (874, 949)):
        p = s.box(x(a), y + .27, x(b), y + .82)
        f.relief("stone:dark", p.difference(p.buffer(-.04, join_style="mitre")), .045, .045, "none")
# Cornices: the stone half stands higher.
h.mould(C, 0, M, 14.25, H, .55)
h.trim(C, x(272), x(312), 13.8, 14.9, .35)
h.mould(C, M - .1, W, 14.4, 16.9, .8)
f.row(C, M, W, .42, .2, 14.95, 15.15, .04, .35)
f.box(C, M - .1, W, H - .4, 16.9, -1.2, .05, (0, 2))
f.box(C, 0, M, H - .01, H, -.6, .05, (0, 2, 3, 4, 5))
f.sweep("slate", [(-.6, H - .1), (-2.2, 18.1), (-4.2, 18.1)], .02, W - .02)
for a, b, n in ((185, 358, 4), (392, 515, 3), (530, 598, 2)):
    h.dormer(x((a + b) / 2), x(b) - x(a), H, 17.3, -.55, -2, "sash:white", n)
# Ground floor.
h.mould(C, 0, W, 4.4, 4.85, .24)
h.trim(C, 0, W, 3.75, 3.85, .05, False, .04)
for a, b in ((140, 178), (290, 340), (603, 648), (957, 1029)):
    h.trim(C, x(a), x(b), 0, 3.75, .1, True, .04)
h.trim(C, 0, x(182), 3.3, 3.6, .2)
f.reveal(K, door, -.5, .04)
h.flat(K, *door.bounds[::2], .05, 3.55, -.5)
f.relief("glass", arch(x(227), .75, 2.55, 3.35, .75, 6), -.48, -.48, "none")
for a, b in ((186, 226), (229, 269)):
    h.flat("slate", x(a), x(b), .15, 2.3, -.48)
h.win(w1, C, 2, 1, -.2, None, K, False, "clear")
h.win(w2, C, 3, 1, -.2, None, K, False, "clear")
h.flat("teal", x(344), x(366), .1, 3.6, -.17)
h.flat(K, x(790), x(950), 2.6, 3.6, -.17)
h.sign("STARBUCKS", x(798), x(944), 2.85, 3.35, -.16, "sash:white", .2)
h.goods(5, 8.5, (1.2, 1.8, 2.3), ("teal", "wood", "sash:white"), 6)
h.counter(8.9, 14.5, "wood", "teal")
for c, d in ((5.6, -1.2), (7.8, -.8), (11, -.9), (13, -1.2), (15, -.8)):
    h.cafe(c, d)
h.lights(4.5, 16, 3.0, -1.2, 7)
h.save()
