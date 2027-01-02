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


C, G, D = "stucco", "stone", "iron"
h = Big("96", BASE | {C: (0xe4e1d8, 0, .85), G: (0xcfccc2, 0, .85), "brick": (0x7c6142, 0, .9), "green": (0x3f6b3a, 0, .9), "flower": (0xd9dccb, 0, .9), "gold": (0xd9a24e, 0, .5)}, [V, V], 18.6)
H, T0 = 18.6, 8.2
h.part(C, H - .05, a=T0)
h.part(C, 4.3, a=-9, b=5.3)
h.part(C, 5.6, d1=5, a=5.3, b=T0)
h.part("brick", 9.0, 5, 90, 5.3, T0)
f, W = h.f, h.W
x = lambda p: T0 + (p - 605) / 605 * (W - T0)
# Meard Street: the low wing and the entrance beside it.
a = [rect(1.75, .62, 1.35, 2.75), rect(3.65, .62, 1.35, 2.75)]
h.face(C, DEEP, 4.1, a, 0, 0, 5.3)
for w in a:
    h.pane(w, C, 2, (.5, .5), -.18, "sash")
f.relief(C, s.Polygon([(0, 4.1), (5.3, 4.1), (5.3, 4.5), (4.9, 4.55), (4.3, 5.0), (1.9, 5.0), (1.4, 4.55), (0, 4.45)]), -.44, 0)
h.trim(G, 0, 5.3, 3.9, 4.12, .14)
d = s.box(5.75, .35, 7.45, 2.35)
h.face(C, DEEP, 5.7, [d], 0, 5.3, T0)
f.reveal(C, d, -.4, 0)
h.flat(D, 5.75, 7.45, .35, 2.35, -.4)
h.flat("slate", 6.55, 7.35, .4, 2.2, -.37)
f.relief(C, s.Polygon([(5.45, 2.75), (7.75, 2.75), (6.6, 3.2)]), 0, .22)
h.trim(C, 5.45, 7.75, 2.62, 2.75, .24)
for k in range(2):
    h.trim(G, 5.7, 7.5, k * .17, k * .17 + .17, .25 - k * .12)
h.trim(D, 0, 5.7, DEEP, .3, .02)
# The tall house: blind windows stay blind.
gl = [s.box(x(920), 1.25, x(962), 3.2), s.box(x(803), 5.0, x(843), 7.1), s.box(x(938), 5.0, x(975), 7.1), s.box(x(812), 9.0, x(854), 10.7), s.box(x(948), 9.0, x(988), 10.7),
      s.box(x(830), 12.6, x(872), 13.6), s.box(x(836), 15.2, x(880), 16.2)]
ar = [arch(x(c), .98, y, y + 1.65, .38, 4) for y in (12.6, 15.2) for c in (993, 1122)]
bl = [s.box(x(675), 5.0, x(722), 7.1), s.box(x(1093), 5.0, x(1135), 7.1), s.box(x(683), 9.0, x(730), 10.7), s.box(x(1100), 9.0, x(1150), 10.7)]
ba = [arch(x(725), .95, y, y + 1.65, .38, 4) for y in (12.6, 15.2)]
door = s.box(x(780), .4, x(866), 2.95)
h.face(C, DEEP, H, gl + ar + bl + ba + [door], 0, T0, W)
for w in gl:
    h.pane(w, C, 2, (.5, .5), -.2, "sash")
for w in ar:
    h.pane(w, C, 3, (.5, .5), -.2)
for w in bl + ba:
    f.reveal(G, w, -.15, 0)
    f.relief(C, w, -.15, -.15, "none")
for w in gl[1:5] + bl:
    a, _, b, y = w.bounds
    h.trim(G, a - .25, b + .25, y + .22, y + .36, .1, False)
for y in (4.55, 8.55, 11.2):
    h.trim(G, T0, W, y, y + .16, .12)
for y in (12.45, 15.05):
    for a, b in ((680, 885), (955, 1190)):
        h.trim(G, x(a), x(b), y, y + .13, .1)
for k in range(1, 7):
    for a, b in ((T0, x(774)), (x(872), W)):
        h.flat("slate", a, b, .55 + k * .55, .57 + k * .55, .006)
h.pane(door, D, 2, (.75, .25), -.25, None, D, "iron", .05, .06)
f.relief(D, s.Polygon([(x(766), 3.1), (x(880), 3.1), (x(823), 3.7)]), 0, .25)
h.trim(D, x(768), x(878), 2.9, 3.1, .25)
for a in (770, 866):
    h.trim(D, x(a), x(a + 11), 0, 2.9, .16)
h.trim(G, x(775), x(871), 0, .2, .25)
h.trim(G, x(775), x(871), .2, .4, .1)
h.trim(D, T0, x(768), DEEP, .5, .03)
h.trim(D, x(880), W, DEEP, .5, .03)
for a in (905, 1200):
    h.trim(D, x(a) - .06, x(a) + .06, .5, H - .2, .1)
for a in (665, 1160):
    h.sign("69", x(a) - .6, x(a) + .6, 11.5, 12.15, .01, "slate", .2)
h.trim(G, T0, W, H - .1, H + .1, .1)
f.box(G, T0, W, H + .09, H + .1, -.55, .1, (0, 2, 3, 4, 5))
# Dean Street.
h.use(1)
f, W, g = h.f, h.W, .42
x = lambda p: (p - 245) / 810 * W
one = [349, 432, 551, 661, 785, 874, 965]
gf = [rect(x(c), .85, 1.35 + g, 3.3 + g) for c in (357, 552, 658, 780, 865)]
door, side = rect(x(441), 1.15, .15 + g, 3.05 + g), arch(x(955), .8, .1 + g, 3.3 + g, .75, 6)
up = [rect(x(c), .85, 5.0, 7.15) for c in one] + [rect(x(c), .85, 9.0, 10.9) for c in one]
ar = [arch(x(c), q, y, y + 1.0 + t, r, 6) for y, t in ((13.1, .2), (15.2, .9)) for c, q, r in ((363, 1.5, .55), (620, 1.58, .55), (903, 2.65, .6))]
h.face(C, DEEP, H, gf + [door, side] + up + ar)
for w in gf + up:
    h.pane(w, C, 2, (.5, .5), -.18)
    a, _, b, y = w.bounds
    h.trim(G, a - .25, b + .25, y + .2, y + .34, .1, False)
for w in ar:
    h.pane(w, C, 5 if w.bounds[2] - w.bounds[0] > 4 else 4, (1,), -.2, G)
h.pane(door, C, 1, (.78, .22), -.4, None, "sash", "gold", .07)
h.flat(D, door.bounds[0] + .08, door.bounds[2] - .08, .2 + g, 2.4 + g, -.36)
h.pane(side, C, 1, (.7, .3), -.3, None, D, "glass", .07, .1)
h.flat("green", side.bounds[0] + .1, side.bounds[2] - .1, .15 + g, 2.3 + g, -.27)
for q in (-.9, .9):
    h.trim(C, x(441) + q - .16, x(441) + q + .16, 0, 3.3 + g, .18)
    h.trim("gold", x(441) + q - .06, x(441) + q + .06, 2.3 + g, 2.65 + g, .1, True, .17)
h.trim(C, x(441) - 1.2, x(441) + 1.2, 3.3 + g, 3.75 + g, .22)
h.mould(G, x(441) - 1.35, x(441) + 1.35, 3.75 + g, 4.1 + g, .25)
for a, b in ((x(300), x(372)), (x(492), x(708)), (x(748), x(1008))):
    h.trim(G, a, b, 4.55, 4.7, .12)
for a, b in ((x(295), x(708)), (x(748), x(1025))):
    h.trim(G, a, b, 8.5, 8.66, .12)
for a, b in ((0, .85), (x(708), x(752)), (W - .65, W)):
    h.trim(C, a, b, 0, H + .25, .12)
h.mould(G, 0, W, 11.9, 13.0, .6)
for k in range(20):
    c = (k + .5) * W / 20
    f.box(G, c - .2, c + .2, 12.0, 12.27, 0, .25, (1, 4))
h.trim(G, 0, W, H - .1, H + .1, .1)
f.box(G, 0, W, H + .09, H + .1, -.55, .1, (0, 2, 3, 4, 5))
for a, b in ((.1, 3.1), (5.3, W - 2.4), (W - 1.1, W - .1)):
    h.trim(D, a, b, 0, .55 + g, .2)
    h.trim("green", a, b, .55 + g, .95 + g, .24)
    h.trim("flower", a, b, .95 + g, 1.08 + g, .22)
h.save()
