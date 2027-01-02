from big_r1 import *
from big_r1 import _bumps, _plain, _relief


SILLS = False


class Run:
    """A wall of several straight pieces, from left to right as the street sees it. s runs along all of them."""

    def __init__(self, h, pts, off=IN):
        P = [np.array(p, float) for p in pts]
        n = [np.array([a[1] - b[1], b[0] - a[0]]) / np.linalg.norm(b - a) for a, b in zip(P, P[1:])]
        Q = [P[0] + off * n[0]] + [P[i] + off * (n[i - 1] + n[i]) / (1 + n[i - 1] @ n[i]) for i in range(1, len(n))] + [P[-1] + off * n[-1]]
        self.h, self.m = h, h.m
        self.fr = [Front(h.m, a, b, inside=(a + b) / 2 + k) for a, b, k in zip(Q, Q[1:], n)]
        self.cum = np.cumsum([0] + [f.length for f in self.fr])
        self.L = self.cum[-1]

    def one(self, c):
        i = min(max(np.searchsorted(self.cum, c) - 1, 0), len(self.fr) - 1)
        return self.fr[i], self.cum[i]

    def cut(self, s0, s1):
        k = len(self.fr)
        for i, f in enumerate(self.fr):
            lo, hi = -9 if i == 0 else self.cum[i], self.L + 9 if i == k - 1 else self.cum[i + 1]
            a, b = max(s0, lo), min(s1, hi)
            if b - a > .01:
                yield f, a - self.cum[i], b - self.cum[i], a == s0, b == s1

    def quad(self, name, s0, s1, h0, h1, d=.03, whole=False):
        if whole:
            f, o = self.one((s0 + s1) / 2)
            parts = [(f, s0 - o, s1 - o)]
        else:
            parts = [p[:3] for p in self.cut(s0, s1)]
        for f, a, b in parts:
            p = [f.at(a, h0, d), f.at(b, h0, d), f.at(b, h1, d), f.at(a, h1, d)]
            self.m.add(name, [[p[0], p[1], p[2]], [p[0], p[2], p[3]]])

    def box(self, name, s0, s1, h0, h1, d0, d1, skip=()):
        if s1 - s0 > 6 and d1 < .9 and d0 > -.2:
            skip = {1, 3, 5, *skip}          # nobody sees these faces of a long band
        for f, a, b, first, last in self.cut(s0, s1):
            sk = {4, *skip} | (set() if first else {5}) | (set() if last else {3}) | ({0} if h0 < 1.5 else set()) | ({1} if h0 > 30 else set())
            _plain(f, name, a, b, h0, h1, d0, d1, tuple(sk))

    def shape(self, name, c, poly, d=.03, d0=None):
        """A flat shape with its middle at c, drawn in metres from there."""
        f, o = self.one(c)
        _relief(f, name, shapely.affinity.translate(poly, c - o, 0), d if d0 is None else d0, d, "none" if d0 is None else "all")

    def win(self, c, w, h0, h1, v=1, r=0, bar="iron", sill=None, back=None, glass="glass", d=.03, hs=None):
        q = lambda n, a, b, y0, y1, e: self.quad(n, a, b, y0, y1, e, True)
        a, b = c - w / 2, c + w / 2
        if back:
            q(back, a - .16, b + .16, h0 - .05, h1 + .18, d)
            d += .025
        q(glass, a, b, h0, h1, d)
        for k in range(1, v + 1 if bar else 1):
            x = a + w * k / (v + 1)
            q(bar, x - .035, x + .035, h0, h1, d + .025)
        for k in range(1, r + 1):
            y = h0 + (h1 - h0) * (hs or k / (r + 1))
            q(bar, a, b, y - .035, y + .035, d + .025)
        if sill and SILLS:
            f, o = self.one(c)
            _plain(f, sill, a - .2 - o, b + .2 - o, h0 - .2, h0, 0, .2, (3, 4, 5))

    def arc(self, name, c, w, h0, h1, d=.03, steps=6, grow=0, d0=None):
        """A window or panel with a round head."""
        r = w / 2 + grow
        t = np.linspace(0, np.pi, steps + 1)
        top = h1 + grow - r
        self.shape(name, c, s.Polygon([(-r, h0), (r, h0), *zip(r * np.cos(t), top + r * np.sin(t))]), d, d0)

    def archwin(self, c, w, h0, h1, v=2, r=2, bar="iron", back="stone", grow=.3, glass="glass", d=.03, steps=6):
        if back:
            self.arc(back, c, w, h0, h1, d, steps, grow)
            d += .03
        self.arc(glass, c, w, h0, h1, d, steps)
        for k in range(1, v + 1):
            x = c - w / 2 + w * k / (v + 1)
            self.quad(bar, x - .035, x + .035, h0, h1 - w / 2 + np.sqrt(max((w / 2) ** 2 - (x - c) ** 2, 0)), d + .025, True)
        for k in range(1, r + 1):
            y = h0 + (h1 - w / 2 - h0) * k / r
            self.quad(bar, c - w / 2, c + w / 2, y - .035, y + .035, d + .025, True)

    def seg(self, name, c, w, h0, rise, t, d0, d1, n=4):
        """A curved hood."""
        u = np.linspace(0, 1, n + 1)
        top = [(-w / 2 + w * q, h0 + rise * (1 - (2 * q - 1) ** 2)) for q in u]
        self.shape(name, c, s.Polygon(top + [(x, y - t) for x, y in top[::-1]]), d1, d0)

    def tri(self, name, c, w, h0, rise, d0, d1):
        self.shape(name, c, s.Polygon([(-w / 2, h0), (w / 2, h0), (0, h0 + rise)]), d1, d0 if d0 < d1 else None)

    def cornice(self, name, s0, s1, h0, h1, out, teeth=0, dark="shade"):
        m = h0 + (h1 - h0) * .55
        e0, e1 = (out if s0 <= 0 else 0), (out if s1 >= self.L - .01 else 0)
        self.box(name, s0 - e0 * .4, s1 + e1 * .4, h0, m, 0, out * .4, (0, 1, 3, 5))
        self.box(name, s0 - e0, s1 + e1, m, h1, 0, out)
        if teeth:
            teeth *= 1.7
            n = round((s1 - s0) / teeth)
            for k in range(n):
                c = s0 + (k + .5) * (s1 - s0) / n
                self.quad(dark, c - teeth * .24, c + teeth * .24, m - .32, m - .02, out * .4 + .03, True)

    def column(self, name, c, h0, h1, r, d=.1, sides=4, cap=True):
        f, o = self.one(c)
        f.lathe(name, c - o, d, [(r, h0), (r * .86, h1)], sides, half=True)
        if cap:
            _plain(f, name, c - o - r * 1.25, c - o + r * 1.25, h1 - r * .8, h1, 0, d + r * 1.15, (1, 4))

    def rail(self, name, s0, s1, h0, h1, d=.5, pitch=.5, slab=None):
        for y in (h0 + .06, h1 - .06):
            self.quad(name, s0, s1, y - .035, y + .035, d)
        n = max(2, round((s1 - s0) / pitch / 2.5))
        for k in range(n + 1):
            c = s0 + k * (s1 - s0) / n
            self.quad(name, c - .022, c + .022, h0, h1, d, True)
        if slab:
            self.box(slab, s0, s1, h0 - .2, h0, 0, d + .05)

    def word(self, text, c, w, h0, h1, d, name, thick=.17):
        f, o = self.one(c)
        self.h.f = f
        _relief(f, name, letters.text(text, c - o - w / 2, c - o + w / 2, h0, h1, thick).simplify(min(.05, .09 * (h1 - h0))), d, d, 'none')

    def awning(self, name, s0, s1, top, low, out, drop=.18):
        f, o = self.one((s0 + s1) / 2)
        p = lambda c, y, d: f.at(c - o, y, d)
        A, B, C, E = p(s0, top, .03), p(s1, top, .03), p(s1, low, out), p(s0, low, out)
        F, G = p(s0, low - drop, out), p(s1, low - drop, out)
        self.m.add(name, [[E, C, B], [E, B, A], [B, C, E], [A, B, E], [F, G, C], [F, C, E]])

    def area(self, s0, s1, d0, d1):
        """The ground between two depths behind the wall."""
        p = lambda c, d: (lambda f, o: tuple(f.a + f.along * (c - o) - f.out * d))(*self.one(c))
        mid = [c for c in self.cum if s0 + .01 < c < s1 - .01]
        xs = [s0 + .001, *mid, s1 - .001]
        return s.Polygon([p(c, d0) for c in xs] + [p(c, d1) for c in xs[::-1]]).buffer(0)

    def shop(self, s0, s1, head, n=3, doors=(1,), frame="iron", g=0., sill=.45, goods=("sash", "wood"), transom=.72, depth=2.3, light="in"):
        """A lit room behind a shopfront of n panes."""
        h = self.h
        h.rooms.append((self, s0, s1, head, g, depth, light))
        xs = np.linspace(s0, s1, n + 1)
        self.quad("clear", s0, s1, g + .04, head, -.14)
        self.quad(frame, s0, s1, DEEP, g + .05, -.1)
        y = g + (head - g) * transom
        self.quad(frame, s0, s1, y - .05, y + .05, -.1)
        for x in xs[1:-1]:
            e = .07
            self.quad(frame, x - e, x + e, g, head, -.09)
        for k in range(n):
            a, b = xs[k] + .05, xs[k + 1] - .05
            if k in doors:
                c = (a + b) / 2
                self.quad(frame, c - .04, c + .04, g, y, -.09, True)
            else:
                self.quad(frame, a, b, g, g + sill, -.11)
                f, o = self.one((a + b) / 2)
                for j in range(1 if n < 7 or k % 2 else 0):
                    x = a + (b - a) * (.4 + .2 * (k % 2)) - o
                    t = g + 1.2 + .45 * ((j + k) % 2)
                    _plain(f, goods[(j + k) % len(goods)], x - .3, x + .3, g + .05, t, -1.1, -.7, (0, 3, 4, 5))
        for f, a, b, *_ in self.cut(s0, s1):
            if b - a > 1.5:
                _plain(f, goods[-1], a + .3, b - .3, g + .05, g + .9, -depth + .05, -depth + .5, (0, 3, 4, 5))


class Block2(Big):
    def __init__(self, key, mats, keep=None):
        self.key, self.j = key, json.loads((HERE / f"{key}.json").read_text())
        self.m = Model(BASE | mats)
        o = self.j["origin"]
        self.p = [np.array([q[0] - o[0], q[1] - o[1]], float) for q in self.j["plan"][:-1]]
        self.plan = s.Polygon([self.p[i] for i in keep] if keep else self.p)
        self.W = self.plan.buffer(-IN, join_style="mitre")
        self.rooms = []

    def run(self, *ids):
        return Run(self, [self.p[i] for i in ids])

    def cap(self, name, shape, y, up=True):
        for p in s.get_parts(shape):
            if p.geom_type != "Polygon" or p.area < .02:
                continue
            for t in s.get_parts(s.constrained_delaunay_triangles(p)):
                c = list(s.geometry.polygon.orient(t).exterior.coords)[:3]
                self.m.add(name, [[(q[0], y, -q[1]) for q in (c if up else c[::-1])]])

    def walls(self, name, shape, y0, y1, top=None):
        for p in s.get_parts(shape):
            if p.geom_type != "Polygon" or p.area < .02:
                continue
            p = s.geometry.polygon.orient(p)
            for ring in (p.exterior, *p.interiors):
                e = np.array(ring.coords)
                for a, b in zip(e, e[1:]):
                    if np.linalg.norm(b - a) < .02:
                        continue
                    v = lambda q, y: (q[0], y, -q[1])
                    self.m.add(name, [[v(a, y0), v(b, y0), v(b, y1)], [v(a, y0), v(b, y1), v(a, y1)]])
        if top:
            self.cap(top, shape, y1)

    def ground(self, wall, G):
        """The storey with the shops, from below the pavement to G."""
        low = self.W
        for r, a, b, head, g, depth, light in self.rooms:
            low = low.difference(r.area(a, b, -.5, depth))
            floor = r.area(a, b, 0, depth)
            self.cap("wood" if "wood" in self.m.materials else "slate", floor, g + .1)
            self.cap(light, floor, head, False)
            r.quad(wall, a, b, head, G, 0)
            for f, x, y, *_ in r.cut(a, b):
                q = lambda t, h: f.at(t, h, -depth + .03)
                self.m.add(light, [[q(x, g), q(y, g), q(y, head)], [q(x, g), q(y, head), q(x, head)]])
        self.walls(wall, low.buffer(-.002).buffer(.002, join_style="mitre"), DEEP, G)

    def done(self):
        print({n: sum(len(t) for t in v) for n, v in self.m.tris.items() if v}, "total", sum(len(t) for v in self.m.tris.values() for t in v))
        self.save()


def dormer(r, c, w, h0, h1, wall, round_, rise=.7, roof="slate", bar="sash", d=-.7):
    f, o = r.one(c)
    _plain(f, wall, c - o - w / 2, c - o + w / 2, h0, h1, d - 1.3, d, (0, 1, 4))
    r.win(c, w * .6, h0 + .45, h1 - .12, 1, 0, bar, d=d + .03)
    if round_:
        n = 3
        u = np.linspace(0, 1, n + 1)
        e = w / 2 + .15
        r.shape(wall, c, s.Polygon([(-e, h1), (e, h1), *[(e - 2 * e * q, h1 + .12 + rise * (1 - (2 * q - 1) ** 2)) for q in u]]), d + .15)
    else:
        r.tri(wall, c, w + .4, h1, rise, d + .15, d + .15)


def corner_house(r, y, cs, w, shop_s, board, g=0., stone="stone", dark="shade", gable=None):
    """The Regent Street corner with three windows, a main cornice, an attic and a curved gable. y scales the heights."""
    L = r.L
    for c in cs:
        for a, b in ((9.25, 10.9), (12.5, 14.2), (15.9, 17.3)):
            r.win(c, w, a * y, b * y, 1, 1 if SILLS else 0, "iron", stone, dark, hs=.68)
        r.box(stone, c - w * .85, c + w * .85, 11.6 * y, 11.85 * y, 0, .28, (1, 3, 5))
        r.box(stone, c - w * .85, c + w * .85, 14.95 * y, 15.2 * y, 0, .28, (1, 3, 5))
        r.win(c, w, 20.1 * y, 21.3 * y, 1, 0, "iron", None, dark)
    r.cornice(stone, 0, L, 8.3 * y, 8.95 * y, .55, .7)
    r.cornice(stone, 0, L, 18.1 * y, 19.7 * y, 1.0, .75)
    r.cornice(stone, 0, L, 21.7 * y, 22.2 * y, .3)
    r.box(stone, 0, L, 5.0 * y, 5.25 * y, 0, .14)
    if gable:
        c, wide = gable
        r.seg(stone, c, wide + .5, 24.1 * y, 1.1 * y, .45, -1.5, .45, 5)
        r.shape(stone, c, s.Polygon([(-wide / 2, 21.9 * y), (wide / 2, 21.9 * y), (wide / 2, 24.1 * y), (wide * .25, 24.8 * y), (-wide * .25, 24.8 * y), (-wide / 2, 24.1 * y)]), .05, -1.5)
        for k in (-1, 1):
            r.box(stone, c + k * wide * .36 - .2, c + k * wide * .36 + .2, 21.5 * y, 24.1 * y, 0, .35, (0,))
        f, o = r.one(c)
        _bumps(f, stone, c - o, 23.1 * y, .65, .05, .25, 6)
        r.seg(stone, c, w * 1.9, 11.9 * y, .55, .2, 0, .32)


S, D, TI, FI = "stone", "shade", "stone:tile", "iron:fin"
h = Block2("01", {S: (0xd6d0c4, 0, .8), D: (0xa39d92, 0, .9), TI: (0x26323a, .1, .4), FI: (0x6f7f86, .1, .5), "wood": (0xa87f52, 0, .7), "awn": (0xd9787a, 0, .8),
                  "gold": (0xf2c67a, 0, .5)}, [0, 1, 5, 6, 7, 8, 10, 11, 12])
h.keep = ("awn", "gold", FI, "in", "wood")
a, tip, b = h.run(6, 5, 1), h.run(7, 6), h.run(10, 8, 7)
c, ch, d = h.run(1, 0), h.run(0, 12), h.run(12, 11, 10)
GA, GB, GC, GD = 0, -.3, 1.25, .4
rows = ((9.9, 11.4), (13, 14.8), (16.5, 18.2), (19.7, 21.1))
TOP = 24


def bay(r, s0, s1, fin, base):
    """One bay of the modern part: a fin, a strip of small windows and a tall glass box."""
    r.box(fin, s0, s0 + .5, base, 22.0, 0, .8, (0, 1))
    w = s1 - s0 - .5
    x = s0 + .5 + w * .3
    for y0, y1 in ((base + .4, 11.4), (12.2, 17.4)):
        r.quad("glass", s0 + .7, x - .15, y0, y1, .06, True)
    r.box(TI, x, s1, base + .1, 19.7, 0, .45, (1, 3))
    for y0, y1 in ((base + .3, 12.9), (13.3, 19.5)):
        r.quad("glass", x + .12, s1 - .05, y0, y1, .48, True)


def modern(r, s0, s1, n, fin, wall, base=7.2):
    r.quad(wall, s0, s1, 5.3, base, .03)
    r.quad(TI, s0, s1, base, 22.0, .03)
    for i in range(n):
        bay(r, s0 + (s1 - s0 - .5) * i / n, s0 + (s1 - s0 - .5) * (i + 1) / n, fin, base)
    r.box(fin, s1 - .5, s1, base, 22.0, 0, .8, (0, 1))
    r.box(S, s0, s1, 22.0, 22.5, 0, .85)
    r.box(TI, s0, s1, 22.5, 25.2, -1, 1.3)
    for i in range(n + 1):
        x = s0 + (s1 - s0 - .5) * i / n
        r.quad(wall, x - .1, x + .65, 0, 5.3, .06, True)


def old(r, s0, s1, cs, pil, w=1.35, g=0., ends=True, v=1):
    """The old hotel: windows between tall pilasters, a ledge and a deep cornice."""
    for q in cs:
        r.quad(D, q - w / 2 - .2, q + w / 2 + .2, 9.5, 21.3, .015, True)
        for (y0, y1), (_, y) in zip(rows, ((0, 9.5), *rows)):
            r.win(q, w, y0, y1, v, 0, "in")
    for p0, p1 in pil:
        r.box(S, p0, p1, 9.5, 21.2, 0, .22, (0, 1, 5))
    r.box(S, s0, s1, 8.6, 9.4, 0, .7)
    r.cornice(S, s0, s1, 21.6, TOP, 1.1, 2.6)


# Sherwood Street.
M0, M1 = 27.5, 82.0
modern(a, M0, M1, 7, FI, TI)
for i in range(7):
    x0, x1 = M0 + 54 * i / 7 + .7, M0 + 54 * (i + 1) / 7 - .15
    if i == 0:
        a.shop(M0 + .1, M0 + 54 * 3 / 7, 5.0, 8, (4, 7), "iron", transom=.62)
    if i > 2:
        a.quad("iron", x0, x1, 0, 5.0, .05)
        if i > 3:
            a.win((x0 + x1) / 2, x1 - x0 - 1.5, 1.0, 3.5, 1, 0, TI, d=.08)
    if i == 0:
        a.quad("iron", x0, x1, 3.2, 4.4, -.05)
        a.word("WHOLE FOODS MARKET", (x0 + x1) / 2, 5.6, 3.55, 3.95, -.02, "in", .2)
old(a, 0, M0, (4, 7.5, 10, 13.5, 17, 19.5, 23.5), ((.3, 1.8), (25.4, 27.2)), v=0)
old(a, M1, a.L, (84.6, 88.2), ((82.3, 83.2), (89.6, a.L - .1)))
for q in (4, 7.5, 10, 13.5, 17, 19.5, 23.5, 84.6, 88.2):
    a.win(q, 1.35, 6.2, 7.9, 1, 0, "in")
    a.win(q, 1.7, 1.2, 4.4, 0, 0)
# The tip has no picture. Only the ledge and the cornice go round it.
tip.box(S, 0, tip.L, 8.6, 9.4, 0, .7)
tip.cornice(S, 0, tip.L, 21.6, TOP, 1.1)
# Glasshouse Street.
N0, N1 = 17, 57
modern(b, N0, N1, 6, S, S)
b.shop(N0 + .1, 53.7, 5.0, 8, (2, 6), "iron", GB, transom=.66)
b.quad("iron", 53.9, N1 - .1, 0, 5.0, .03)
b.box("iron", 53, 58.5, 5.3, 5.6, .1, 2.6)
left = (2.2, 5, 8.2, 11.4, 14.2)
right = (59.6, 63.2, 66.2, 69.2, 75.2, 79.6)
old(b, 0, N0, left, ((.2, 1.2), (15.5, 16.9)), v=0)
old(b, N1, b.L, right, ((57.2, 58.4), (70.8, 72.3), (81.2, b.L - .1)), v=0)
for q in (*left[:1], *left[4:], *right):
    b.win(q, 1.35, 6.2, 7.9, 1, 0, "in")
    b.win(q, 1.5, .9, 4.4, 0, 0)
for q in left[1:4]:
    b.win(q, 1.7, 6.0, 7.9, 1, 1, back=D)
b.shop(6.2, 10.2, 4.6, 3, (1,), "iron", GB, transom=.7)
for q in (5.6, 10.8):
    b.box("gold", q - .12, q + .12, 1.9, 3.5, 0, .14, (0, 1, 3, 4, 5))
# Brewer Street.
Q0 = 12.7
modern(c, Q0, c.L - .1, 6, FI, TI, 7.3)
span = c.L - .1 - Q0 - .5
c.shop(Q0 + .1, c.L - .2, 5.05, 12, (3, 7), "iron", GC, transom=.8, goods=("iron", "wood"), light="wood")
c.quad("iron", Q0 + span / 6 + .7, Q0 + span / 3 - .15, 4.3, 5.05, -.06)
c.word("STONE ISLAND", Q0 + span * 1.5 / 6, 3.6, 4.5, 4.86, -.04, "gold", .18)
cc = (1.75, 4.75, 7.55, 9.9)
old(c, 0, Q0, (1.9, 4.9, 7.4, 9.9), ((.1, .9), (11.2, 12.5)), ends=False)
for q in cc:
    c.win(q, 1.4, 6.2, 8.0, 1, 0, "in")
c.shop(1.0, 2.7, 4.4, 1, (), "iron", GC)
c.shop(4.1, 8.3, 4.4, 3, (1,), "iron", GC)
c.shop(9.1, 10.8, 4.4, 1, (), "iron", GC)
f, o = c.one(5)
h.f = f
for x0, x1, x in ((.5, 3.1, 1.8), (3.8, 8.5, 6.2), (8.9, 11.2, 10.05)):
    c.awning("awn", x0, x1, 5.15, 4.4, .9, .42)
    if x == 6.2:
        c.word("CLAYS", x, 1.6, 4.02, 4.36, .93, "iron", .2)
for q in (3.4, 8.7):            # scrolls below the ledge
    c.box(S, q - .3, q + .3, 7.3, 8.6, 0, .5, (1,))
    c.box(S, q - .2, q + .2, 6.3, 7.3, 0, .25, (1,))
# The cut corner and Air Street.
for y0, y1 in ((2.5, 4), (6.2, 7.5), *rows[:3]):
    ch.win(ch.L / 2, .7, y0, y1, 0, 0)
ch.box(S, 0, ch.L, 8.6, 9.2, 0, .5)
ch.cornice(S, 0, ch.L, 21.6, TOP, 1.1)
E = 16.6
X = lambda r: r - 2
ds = [X(r) for r in (6.7, 9.0, 11.3, 13.9, 16.6)]
old(d, 0, E, ds, [(X(r) - .25, X(r) + .25) for r in (5.6, 7.85, 10.2, 12.6, 15.25)])
old(d, E, d.L, (19.2, 22.2, 24.9, 28.0), ((E + .1, E + 1.7), (20.5, 21.1), (26.3, 26.9)), v=0)
for q in ds:
    d.win(q, 1.25, 6.2, 7.8, 1, 0, "in")
    d.win(q, 1.3, 1.5, 4.6, 0, 0)
for q in (19.3, 22.6, 25.6, 28.3):
    d.win(q, 1.4, 6.2, 8.0, 0, 0)
d.win(19.2, 1.5, 2.9, 5.0, 0, 0)
d.shop(21.4, 28.0, 5.0, 3, (0, 1), "iron", GD, transom=.9, light="wood")
d.quad("iron", 21.4, 28.0, 4.75, 5.3, .05)
d.box(S, E, E + 1.8, 0, 8.4, 0, .14, (1,))
for q in (20.9, 28.5):
    d.box("gold", q - .12, q + .12, 2.2, 3.8, 0, .14, (0, 1, 3, 4, 5))
d.rail("iron", .6, E - .2, .5, 1.5, .14, .6)
for x in (.4, 7.2, 14.2):
    d.box(S, x - .3, x + .3, 0, 1.7, 0, .15)
x = X(11.3)
d.rail("iron", x - 1.1, x + 1.1, 9.4, 10.4, .9, .3, S)
h.ground(S, 5.5)
h.walls(S, h.W, 5.5, TOP, "slate")
# Above the cornice the roofs step back.
inner, core = h.W.buffer(-4, join_style="mitre"), h.W.buffer(-11, join_style="mitre")
stone = s.union_all([a.area(-9, 27, -2, 30), c.area(-9, 12.5, -2, 12), d.area(-9, d.L + 9, -2, 15)])
h.walls(S, h.W.buffer(-1.8, join_style="mitre").intersection(stone), TOP, 27.5, "slate")
h.walls("slate", inner, TOP, 33.0, "slate")
h.walls("slate", core, 33.0, 36.2, "slate")
h.done()
