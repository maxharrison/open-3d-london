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


B, Y, D = "brick", "stucco", "iron"
h = Big("94", BASE | {B: (0x79593f, 0, .9), Y: (0xc2a36a, 0, .85), "brick:dark": (0x5f4431, 0, .9), "green": (0x4d6a3a, 0, .9)}, [V, V], 14.6)
H, E = 14.6, 11.4
h.part(B, H - .05, d1=9.75)
h.part(B, 16.1, 9.75, 25.4)
h.part(Y, E - .05, 25.4)
f, W = h.f, h.W
# Dean Street.
bays = [1.35 + 2.3 * k for k in range(9)]
rows = [(4.65, 6.6), (8.0, 9.95), (11.4, 13.0)]
ups = [rect(c, 1.06, a, b) for a, b in rows for c in bays]
low = [rect(c, 1.06, 1.3, 3.3) for c in bays if c != bays[4]]
c = bays[4]
door = s.box(c - .62, .1, c + .62, 2.65)
h.face(B, DEEP, H, ups + low + [door])
for w in ups + low:
    h.pane(w, B, 2, (.68, .32), sill="stone")
    if w.bounds[1] > 4:
        x0, _, x1, y1 = w.bounds
        f.relief("brick:dark", s.Polygon([(x0, y1), (x1, y1), (x1 + .16, y1 + .34), (x0 - .16, y1 + .34)]), .012, .012, "none")
for w in low:
    a, _, b, y = w.bounds
    h.flat("stone", (a + b) / 2 - .1, (a + b) / 2 + .1, y, 3.7, .05)
    f.box("green", a, b, .95, 1.25, 0, .2, (0, 3, 4, 5))
for a, b in ((0, c - 1.6), (c + 1.6, W)):
    h.trim("stone", a, b, 3.7, 3.92, .1)
h.trim("stone", 0, W, H - .1, H + .05, .07, False)
f.box("stone", 0, W, H + .05, H + .06, -.55, .07, (0, 2, 3, 4, 5))
for x in (bays[2] + 1.05, bays[5] + 1.05):
    h.trim(D, x - .07, x + .07, 0, 12.6, .12)
    h.trim(D, x - .3, x + .3, 12.9, 13.8, .4)
    h.trim(D, x - .17, x + .17, 12.5, 12.9, .25)
# The porch, pressed flat against the wall.
f.reveal("stone", door, -.38, 0)
h.flat("iron", *door.bounds[::2], .1, 2.65, -.38)
h.flat("slate", c - .5, c - .05, .15, 2.55, -.35)
h.flat("stone", c - 1.0, c + 1.0, 2.65, 3.95, .03)
f.relief("sash", arch(c, .75, 2.85, 3.7, .75), .03, .1)
for q in (-1, 1):
    h.trim("sash", c + q * .8 - .12, c + q * .8 + .12, 0, 3.9, .12)
    h.trim("sash", c + q * 1.3 - .17, c + q * 1.3 + .17, 0, 3.75, .24)
    h.trim("sash", c + q * 1.3 - .25, c + q * 1.3 + .25, 3.75, 3.95, .26)
    h.trim("sash", c + q * 1.3 - .23, c + q * 1.3 + .23, 0, .18, .26)
h.trim("sash", c - 1.6, c + 1.6, 3.95, 4.25, .25)
f.relief("sash", s.Polygon([(c - 1.75, 4.25), (c + 1.75, 4.25), (c, 5.0)]), 0, .26)
f.relief("stone", s.Polygon([(c - 1.15, 4.34), (c + 1.15, 4.34), (c, 4.83)]), .27, .27, "none")
h.rail(D, 0, c - 1.6, 0, 1.15, .25, .42)
h.rail(D, c + 1.6, W, 0, 1.15, .25, .42)
f.sweep("slate", [(-.45, H - .1), (-6.3, 18.5), (-8, 18.5), (-9.6, 16)], .02, W - .02)
for b in bays:
    h.dormer(b + .1, 1.15, H, 15.75, -.5, -2.5)
h.chimneys(B, H + .5)
# Richmond Mews, painted yellow.
h.use(1)
f, W, g = h.f, h.W, .38
step = W / 9
bays = [step * (k + .5) for k in range(9)]
ups = [rect(c, 1.9, a + g, b + g) for a, b in ((4.65, 6.6), (8.0, 9.6)) for c in bays]
low = [rect(bays[k], 1.85, .95 + g, 3.2 + g) for k in (0, 1, 2, 3, 5, 6)]
door, gate = rect(bays[4], 1.75, g, 3.15 + g), s.box(bays[7] - 1.1, g, W - .15, 3.15 + g)
h.face(Y, DEEP, E, ups + low + [door, gate])
for w in ups:
    h.pane(w, Y, 2, (.68, .32), -.12, "slate")
for w in low:
    x0, y0, x1, y1 = w.bounds
    h.pane(w, Y, 2, (.68, .32), -.12)
    for k in range(5):
        x = x0 + (k + .5) * (x1 - x0) / 5
        h.flat(D, x - .02, x + .02, y0, y1, .03)
    for y in (y0 + .1, y1 - .35, y1 - .08):
        h.flat(D, x0 - .05, x1 + .05, y - .025, y + .025, .035)
h.pane(door, "brick:dark", 2, (.78, .22), -.3, None, D, "iron", .04, .05)
h.flat("slate", door.bounds[0] + .1, door.bounds[2] - .1, 2.55 + g, 3.0 + g, -.25)
f.reveal(Y, gate, -.3, 0)
h.flat(D, *gate.bounds[::2], g, 3.15 + g, -.3)
h.trim("slate", 0, W, E - .05, E + .12, .14, False)
f.box("slate", 0, W, E + .11, E + .12, -.5, .14, (0, 2, 3, 4, 5))
for x in (.08, step * 2, step * 7):
    h.trim(D, x - .06, x + .06, g, E, .12)
f.sweep("slate", [(-.45, E), (-3.6, 14.0), (-7, 14.0), (-10.2, E)], .02, W - .02)
for b in bays:
    h.dormer(b, 1.15, E + .1, 12.9, -.45, -2.4)
h.save()
