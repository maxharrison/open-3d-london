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


B, C, P, K, L, IN2 = "brick", "stone", "sash:pink", "iron", "sash:lime", "stucco:in"
h = Big("109", BASE | {B: (0x84483a, 0, .9), C: (0xdedacf, 0, .8), P: (0xd9a9b4, 0, .7), L: (0xb4cc2c, 0, .6), IN2: (0xe6d2b4, 0, .8), "wood": (0x5a3826, 0, .7), "lamp": (0xffb860, 0, .4), "red": (0x9c3a34, 0, .7)}, [V], 12.5)
H, head, G = 12.5, 3.9, 5.55
h.body(B, head, inner=IN2, floor="wood", cap=0)
f, W = h.f, h.W
bays = [G + q for q in (1.82, 4.93, 8.42, 12.06)]
bays += [W - b for b in bays[::-1]]
A, Z = bays[1], bays[6]
one = [rect(c, 1.2, 4.5, 6.05) for c in bays]
two = [rect(c, 1.2, 7.45, 8.95) for c in bays]
three = [rect(c, 1.2, 10.55, 11.7) for c in bays]
gab = [[rect(c, 1.95, 4.55, 6.15), rect(c, 1.95, 7.55, 9.05), rect(c, 1.95, 10.3, 11.85)] for c in (G / 2, W - G / 2)]
doors = [arch(c, .55, .1, 2.85, .55, 6) for c in (A, Z)]
shops = [(s.box(1.0, 1.15, 3.9, 2.75), P, 2), (s.box(9.0 + G - 2.4, .6, 15.6, 3.1), "wood", 2), (s.box(16.3, .6, 20.0, 3.1), "wood", 2), (s.box(20.7, .6, 23.4, 3.1), "wood", 2), (s.box(23.9, .1, 26.3, 3.1), "wood", 1),
         (s.box(Z + 1.25, .15, Z + 2.9, 3.15), L, 1), (s.box(Z + 3.0, .15, W - G - .2, 3.15), L, 1), (s.box(W - G + 1.0, .6, W - 1.95, 3.05), "sash", 1)]
pd, sd = s.box(5.1, .1, 6.7, 2.6), s.box(W - 1.85, .1, W - .8, 2.9)
holes = one + two + three + gab[0] + gab[1] + doors + [q[0] for q in shops] + [pd, sd]
h.face(B, DEEP, H, holes)
for w in one + two + three:
    h.pane(w, B, 2, (.5, .5), -.15, C if w.bounds[1] < 10 else None)
for c in bays:
    f.relief(C, arch(c, .85, 6.18, 6.75, .5, 5), .1, .1, "none")
    h.trim(C, c - .95, c + .95, 9.05, 9.4, .16, False)
for a, b in ((G, W - G),):
    h.mould(C, a, b, 9.65, 10.45, .35)
    h.trim(C, a, b, 11.95, 12.15, .08, False)
    h.trim("slate", a, b, 12.15, 12.5, .25)
f.sweep("slate", [(.05, 12.48), (-2.0, 14.9), (-4.5, 15.6), (-6.5, 15.2), (-8.9, 12.2)], .05, W - .05)
for c in bays:
    h.dormer(c, 1.5, 12.95, 14.25, -.3, -1.6, "sash", 2)
# The two gables.
for c, ws in zip((G / 2, W - G / 2), gab):
    a, b = c - G / 2, c + G / 2
    t = np.linspace(0, np.pi, 6)
    top = s.Polygon([(a, H), (b, H), (b, 13.9), (b - .7, 14.3), (b - 1.35, 15.2), (b - 1.35, 15.5), *zip(c + 1.25 * np.cos(t), 15.5 + .85 * np.sin(t)), (a + 1.35, 15.5), (a + 1.35, 15.2), (a + .7, 14.3), (a, 13.9)])
    lun = arch(c, .85, 12.95, 13.75, .8, 6)
    f.relief(B, top, -.5, 0)
    edge = top.difference(s.affinity.translate(top, 0, -.17)).intersection(s.box(a, 13.7, b, 20))
    f.relief(C, edge.buffer(.02, join_style="mitre").simplify(.02), 0, .12, "none")
    f.box(B, a + 1.4, b - 1.4, 13, 15.4, -3.2, -.3, (0, 2))
    bay = s.union_all([s.box(c - 1.3, 4.1, c + 1.3, 12.9), arch(c, 1.3, 12.8, 14.25, 1.25, 8)])
    f.relief(C, bay.difference(s.union_all(ws)), .08, .08, "none")
    for q in (-1.3, 1.3):
        f.box(C, c + q - .01, c + q + .01, 4.1, 12.9, 0, .08, (0, 1, 2, 4))
    f.relief("glass", lun, .1, .1, "none")
    for q in (-.3, .3):
        h.flat("sash", c + q - .03, c + q + .03, 12.95, 13.6, .12)
    h.trim(C, c - .16, c + .16, 13.8, 14.7, .2)
    h.trim(C, c - 1.2, c + 1.2, 12.72, 12.92, .2)
    for w in ws:
        h.pane(w, C, 3, (.5, .5), -.1, C)
    for y0, y1, o in ((9.9, 10.15, .1), (12.55, 12.9, .05), (7.0, 7.2, .05)):
        for p, q in ((a, c - 1.3), (c + 1.3, b)):
            if y0 > 7.1 or c < 9:
                h.trim(C, p, q, y0, y1, o, False)
    h.trim(C, c - 1.45, c + 1.45, 9.4, 9.7, .2)
    f.relief("slate", rect(c, .5, 6.6, 7.0), .09, .09, "none")
for x in (G, W - G):
    h.trim(K, x - .05, x + .05, 3.9, 12.2, .1)
# The stone doors under bays two and seven.
for c, d in zip((A, Z), doors):
    f.relief(C, s.box(c - 1.1, 0, c + 1.1, 3.9).difference(d), .1, .1, "none")
    f.reveal(C, d, -.5, .1)
    f.relief(K, d, -.5, -.5, "none")
    h.flat("slate", c - .4, c + .1, .2, 2.1, -.47)
    for q in (-.9, .9):
        h.trim(C, c + q - .15, c + q + .15, 0, 2.6, .12, False, .1)
    h.trim(C, c - 1.1, c + 1.1, 2.55, 2.75, .15, True, .1)
    h.trim(C, c - 1.2, c + 1.2, 3.75, 4.0, .25)
    f.relief(C, s.box(c - 1.02, 4.0, c + 1.02, 6.9).difference(rect(c, 1.2, 4.5, 6.05)), .06, .06, "none")
    h.trim(C, c - 1.02, c + 1.02, 6.85, 7.0, .14)
    for q in (-1.45, 1.45):
        h.flat(C, c + q - .2, c + q + .2, 4.9, 5.6, .04)
# Shopfronts.
def front(name, a, b, out=.02, top=head):
    hs = [q for q in holes if q.bounds[1] < 3 and q.bounds[0] > a - .01 and q.bounds[2] < b + .01]
    f.relief(name, s.box(a, 0, b, top).difference(s.union_all(hs)), out, out, "none")
front(P, 0, A - 1.1)
front(K, A + 1.1, Z - 1.1)
front(L, Z + 1.1, W - G)
front(P, W - G, W)
for w, name, n in shops:
    h.shopwin(w, name, n, name)
h.leaf(pd, P, P, 0, -.3, "wood")
h.leaf(sd, P, "sash", .5, -.15, "glass")
h.trim(P, 0, A - 1.1, 3.15, 3.95, .08, False, .1)
h.trim(K, A + 1.1, Z - 1.1, 3.4, 4.0, .08, False, .1)
h.trim(L, Z + 1.1, W - G, 3.25, 3.95, .08, False, .1)
h.trim(P, W - G, W, 3.2, 3.95, .08, False, .1)
h.sign("EL&N", 1.1, 3.2, 3.33, 3.78, .185, "red", .2)
h.sign("EL&N", 5.0, 7.1, 3.33, 3.78, .185, "red", .2)
h.sign("BUSABA", 23.2, 25.8, 3.5, 3.88, .185, C, .19)
h.sign("SCRIBBLER", Z + 1.4, W - G - .3, 3.4, 3.8, .185, K, .17)
h.sign("SNOWFLAKE", W - G + .6, W - .8, 3.38, 3.78, .185, "red", .17)
for a, b in ((11.9, 15.8), (16.2, 20.1), (20.6, 26.4)):
    f.sweep("red", [(.55, 3.05), (.55, 3.15), (.12, 3.4)], a, b, False)
f.box("wood", 1.3, 4.4, .04, 1.05, -1.9, -1.4, (0, 3, 4, 5))
h.goods(Z + 1.5, W - G - .5, (.8, 1.7), ("red", L, "sash"), 5)
h.goods(13, 25, (1.8,), ("wood", "lamp", "red"), 3)
f.box("sash", W - G + 1, W - 2.2, .04, 1.05, -1.9, -1.4, (0, 3, 4, 5))
for c in (13.2, 18.1, 22):
    h.cafe(c, -1.0)
h.save()
