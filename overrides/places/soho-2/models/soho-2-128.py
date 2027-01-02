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


B, C, K = "brick", "stone", "iron"
h = Big("128", BASE | {B: (0x7e4437, 0, .9), C: (0xa5917a, 0, .85), "stone:pale": (0xc4bba8, 0, .85), "brick:dark": (0x5e332b, 0, .9), "lamp": (0xe8b860, 0, .5)}, [V, V], 17.6)
H = 17.6
h.plan = h.plan.simplify(.6)
bands = h.j["roofs"]
for k, r in enumerate(bands):
    h.part(B, H - .05 if k == 0 else min(r["height"], 21.6), r["from_front"] if k else -1, r["to"] if r is not bands[-1] else 90)


def front(bays, wide, entry, pav, g, r=1.15):
    """Round arches below, two floors of wide windows, and an attic over the great cornice. entry: the way in at some of the bays."""
    f, W = h.f, h.W
    gf = [arch(c, r, .1 if e else 1.85 + g, 4.1 + g, r, 5) for c, e in zip(bays, entry)]
    base = [rect(c, 2.1, .1 + g, 1.35 + g) for c, e in zip(bays, entry) if not e]
    one = [rect(c, wide, 6.55, 7.95) for c in bays]
    two = [rect(c, wide, 9.75, 11.45) for c in bays]
    att = [rect(c, wide, 14.7, 15.55) for c in bays]
    h.face(B, DEEP, H, gf + one + two + att)
    for w in one + two:
        h.pane(w, B, 3, (.5, .5) if w.bounds[1] > 9 else (1,), -.3, None, K)
    for w in att:
        h.pane(w, B, 2, (1,), -.3, None, K)
    for w in base:
        f.relief(K, w, .01, .01, "none")
    for w, c, e in zip(gf, bays, entry):
        if e == "lit":
            h.pane(w, B, 4, (.62, .38), -.38, None, K, "lamp", .08, .07)
        elif e == "open":
            f.reveal(B, w, -.38, 0)
            f.relief("brick:dark", w, -.38, -.38, "none")
            h.flat(K, c - .1, c + .9, .1, 2.6, -.35)
        elif e:
            h.pane(w, B, 2, (.62, .38), -.38, None, K, "slate", .1, .08)
        else:
            h.pane(w, B, 3, (.5, .5), -.35, None, K)
            h.trim("stone:pale", c - 1.3, c + 1.3, 1.7 + g, 1.85 + g, .12, False)
        ring = arch(c, r + .55, 2.95 + g, 4.1 + g + .55, r + .55, 5).difference(arch(c, r + .38, 2 + g, 4.1 + g + .38, r + .38, 5))
        f.relief(C, ring, .06, .06, "none")
        h.trim(C, c - .14, c + .14, 4.1 + g, 4.75 + g, .12, False)
    edge = [0, *[q for c in bays for q in (c - r, c + r)], W]
    for a, b in zip(edge[::2], edge[1::2]):
        h.trim(C, a, b, 2.62 + g, 2.86 + g, .12, False)
        h.trim("stone:pale", a, b, DEEP, .35 + g, .1, False)
    h.trim(C, 0, W, 5.0, 5.12, .06, False)
    h.mould(C, 0, W, 5.75, 6.5, .4)
    for y0, y1 in ((8.05, 8.35), (9.45, 9.72), (11.5, 11.9)):
        h.trim(C, 0, W, y0, y1, .07, False)
    for c in bays:
        if c not in pav:
            t = np.linspace(-1, 1, 4)
            q = [(c + 1.6 * k, 12.45 + .45 * (1 - k * k)) for k in t]
            f.relief(C, s.Polygon(q + [(a, b + .16) for a, b in q[::-1]]), .09, .09, "none")
        h.trim(C, c - .13, c + .13, 15.6, 16.35, .1, False)
    h.mould(C, 0, W, 13.1, 14.5, .75)
    h.trim(C, 0, W, 16.3, 16.5, .07, False)
    h.trim("slate", 0, W, H - .15, H + .1, .2, False)
    f.box("slate", 0, W, H + .09, H + .1, -.6, .2, (0, 2, 3, 4, 5))


P = 4.9
W = h.W
mid = [P + (W - 2 * P) / 6 * (k + .5) for k in range(6)]
front([P / 2, *mid, W - P / 2], 2.4, ["open", 0, 0, 0, 0, 0, 0, "open"], (P / 2, W - P / 2), 0)
f = h.f
for c in (P / 2, W - P / 2):
    for q in (-P / 2 + .4, P / 2 - .4):
        h.trim(C, c + q - .4, c + q + .4, 6.5, 13.1, .14)
        h.trim(C, c + q - .47, c + q + .47, 12.0, 12.25, .2, False)
    h.trim(C, c - 2.45, c + 2.45, 13.0, 14.52, .8)
    f.relief(C, s.box(c - 1.6, 12.0, c + 1.6, 13.1), .05, .05, "none")
h.use(1)
W = h.W
five = [2.45 + 4.49 * k for k in range(5)]
front(five, 2.4, ["door", "lit", "door", 0, 0], (), -.17)
h.trim(K, five[1] - 1.5, five[1] + 1.5, 5.14, 5.7, .05)
h.sign("MEDIUS", five[1] - 1.4, five[1] + 1.4, 5.22, 5.62, .055, "stone:pale", .17)
h.rail(K, 0, five[1] - 1.3, -.17, 1.3, .22, .8)
h.rail(K, five[1] + 1.3, W, -.17, 1.3, .22, .8)
h.save()
