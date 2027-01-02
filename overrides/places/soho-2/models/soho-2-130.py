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


B, C, N, K, V2, IN2 = "brick", "stone", "sash:blue", "iron", "brick:blue", "stucco:in"
h = Big("130", BASE | {B: (0x8b4c3b, 0, .9), C: (0xc9c3b4, 0, .85), N: (0x2c4f63, 0, .6), V2: (0x666a7c, 0, .8), IN2: (0xe2d6c0, 0, .8), "brick:dark": (0x693629, 0, .9), "red": (0xe08a78, 0, .6), "wood": (0x7a5232, 0, .7)}, [V], 13.2)
H, head = 13.2, 3.55
h.body(B, head, inner=IN2, floor="wood")
f, W = h.f, h.W
x = lambda p: np.interp(p, (465, 740, 895, 1290), (0, 10.5, 15.35, W))
M = W / 2
side = [1.85, 4.45, 7.1, 9.7]
side += [W - c for c in side[::-1]]
rows = [(4.35, 5.95), (7.05, 8.65), (9.75, 11.4)]
win = [rect(c, 1.1, a, b) for a, b in rows for c in side]
thin = [rect(M + q, .55, a, b) for a, b in rows for q in (-1.93, 1.93)]
mid = [rect(M, .95, 6.2, 7.3), rect(M, .95, 8.9, 10.05), rect(M, .95, 11.6, 12.75)]
door = s.box(M - .68, .05, M + .68, 2.35)
pas = lambda a, b, y0=.1, y1=2.95: s.box(x(a), y0, x(b), y1)
a1, a2, a3 = pas(472, 502), pas(506, 560, .6), pas(564, 588, .6)
b1, b2 = pas(616, 712, .55), pas(716, 742)
c1, c2 = pas(864, 893), pas(899, 1017, .65)
e1, e2, e3 = pas(1050, 1078), pas(1088, 1180, .65), pas(1194, 1236)
low = [a1, a2, a3, b1, b2, c1, c2, e1, e2, e3, door]
h.face(B, DEEP, H, win + thin + mid + low)
for w in win:
    h.pane(w, B, 2, (.5, .5), -.1, "brick:dark", e=.09)
for w in thin:
    h.pane(w, B, 1, (.5, .5), -.1, "brick:dark")
for w in mid:
    h.pane(w, B, 2, (1,), -.15, "brick:dark")
# The middle part stands out a little and ends in the clock gable.
for q in (-2.38, 2.38):
    h.trim("brick:dark", M + q - .05, M + q + .05, 4.0, H - .9, .05)
for q in (-1.3, 1.3):
    h.trim(B, M + q - .25, M + q + .25, 4.1, H - .8, .09)
h.trim("brick:dark", M - 1.0, M + 1.0, 5.75, 6.05, .14)
for a, b in ((0, M - 2.45), (M + 2.45, W)):
    h.mould(C, a, b, H - .85, H, .45)
    f.box(C, a, b, H - .01, H, -.6, .05, (0, 2, 3, 4, 5))
for a, b in ((M - 2.6, M - .75), (M + .75, M + 2.6)):
    h.mould(C, a, b, H - .85, H + .05, .55)
for c in side:
    h.trim(C, c - .12, c + .12, 11.5, H - .6, .15, False)
t = np.linspace(0, 1, 5)
sweep = [(2.4 - 1.3 * np.sin(k * np.pi / 2), 14.9 + 1.3 * (1 - np.cos(k * np.pi / 2))) for k in t]
half = [(2.4, H), (2.4, 14.7), *sweep, (1.1, 17.0)]
g = s.Polygon([(M + a, b) for a, b in half] + [(M - a, b) for a, b in half[::-1]])
f.relief(B, g, -.5, 0)
f.box(B, M - 1.1, M + 1.1, H, 17.0, -1.4, -.5, (0, 2))
f.box(B, M - 2.4, M + 2.4, H - .3, 14.7, -2.5, -.5, (0, 2))
for q in (-1, 1):
    e = [(M + q * a, b) for a, b in half[1:-1]]
    f.relief(C, s.LineString(e).buffer(.08, cap_style="flat", join_style="mitre"), .04, .04, "none")
    w = rect(M + q * 1.93, .5, 13.4, 14.4)
    h.flat("sash", *w.bounds[::2], 13.4, 14.4, .02)
    h.flat("glass", w.bounds[0] + .07, w.bounds[2] - .07, 13.47, 14.33, .045)
ped = s.Polygon([(M - 1.6, 17.0), (M + 1.6, 17.0), (M + 1.6, 17.35), (M, 18.5), (M - 1.6, 17.35)])
f.relief(C, ped, -1.4, .35)
f.relief(B, s.Polygon([(M - .75, 17.1), (M + .75, 17.1), (M, 17.7)]), .36, .36, "none")
clock = s.Point(M, 15.6).buffer(.62, quad_segs=3)
f.relief(C, clock, 0, .08)
f.relief("sash", clock.buffer(-.1), .09, .09, "none")
f.sweep("slate", [(-.45, H - .1), (-3.6, 16.2), (-6.6, 16.2), (-10, H - .3)], .02, W - .02)
for c in side:
    h.dormer(c, 1.5, H, 14.35, -.5, -1.6)
h.chimneys(B, 14.5)
# Ground floor: blue brick piers with scrolls, a long thin cornice, and four shops.
def front(name, a, b):
    f.relief(name, s.box(a, 0, b, 3.0).difference(s.union_all(low)), .03, .03, "none")
front(N, 0, x(592))
front(K, x(610), x(745))
front("brick:dark", x(765), x(842))
front(N, x(860), W)
for a, b in ((590, 612), (745, 765), (842, 860), (1022, 1046), (1240, 1290)):
    h.trim(V2, x(a), x(b), 0, 2.95, .14)
    h.trim(C, x(a) - .03, x(b) + .03, 2.95, 3.55, .18)
    h.trim(C, x(a) - .06, x(b) + .06, 3.55, 3.85, .25)
h.trim(V2, 0, x(470), 0, 2.95, .14)
for a, b in ((0, x(764)), (x(843), W)):
    h.mould(C, a, b, 3.7, 3.95, .26)
for a, b, n in ((0, x(590), N), (x(612), x(745), C), (x(860), x(1022), N), (x(1046), x(1240), N)):
    h.trim(n, a, b, 2.98, 3.7, .09)
h.sign("THE DECK SOHO", x(868), x(1016), 3.16, 3.5, .095, "red", .18)
# The way in: a round window in a hooded arch.
f.relief(C, s.union_all([s.box(x(765), 2.35, x(842), 3.7), arch(M, 1.05, 3.5, 4.6, 1.0, 8)]), 0, .12)
f.relief("sash", arch(M, 1.05, 3.7, 4.6, .9, 8).difference(arch(M, .85, 3.6, 4.42, .75, 8)), .13, .22)
f.relief(K, s.Point(M, 3.55).buffer(.48, quad_segs=3), .135, .135, "none")
h.trim("sash", M - .5, M + .5, 2.5, 2.85, .04, True, .12)
h.leaf(door, "brick:dark", "sash", 0, -.3)
h.flat("sash", M - .04, M + .04, .1, 2.3, -.24)
for w, n, m in ((a2, 2, N), (a3, 1, N), (b1, 3, K), (c2, 4, N), (e2, 2, N)):
    h.shopwin(w, m, n, m)
for w, m in ((a1, N), (b2, K), (c1, N), (e3, N)):
    h.leaf(w, m, m, .5)
f.reveal(N, e1, -.1, 0)
h.flat(N, *e1.bounds[::2], .1, 2.95, -.1)
for k in range(9):
    h.flat(K, e1.bounds[0] + .1, e1.bounds[2] - .1, .3 + k * .29, .38 + k * .29, -.08)
h.flat("red", x(618), x(710), .12, .45, .04)
h.counter(1.5, 4, "wood", "sash")
h.goods(6, 9.8, (1.1, 1.8), ("red", "sash", "wood"), 4)
h.goods(16.5, 24, (1.1, 1.8), ("sash", "wood", "red"), 6)
h.cafe(18, -1.0)
h.cafe(22, -1.0)
h.save()
