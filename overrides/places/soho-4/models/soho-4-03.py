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


S, D = "stone", "shade"
h = Block2("03", {S: (0xcabdaa, 0, .8), D: (0x93887a, 0, .9), "wood": (0x94704c, 0, .7), "gold": (0xf0c070, 0, .5), "awn": (0xe2b52c, 0, .8)},
            [0, 4, 6, 7, 8, 9, 11, 13, 14, 15, 17, 18, 21, 25, 26])
h.keep = ("gold", "awn")
d = h.run(25, 21, 18, 17, 15, 14)
pic, fo = h.run(14, 13, 11), h.run(11, 9)
a, c_, b = h.run(9, 8, 7), h.run(7, 6), h.run(6, 4)
X = lambda r: (r - 2.9) * d.L / 70.6
L = d.L
C0, C1 = 20.0, 22.4
rows = ((8.7, 11.3), (13.0, 15.5), (17.1, 18.7))
cols = (14.4, 18.2, 22, 25.7, 29.3, 32.9, 36.6, 40.2, 43.9, 47.7, 51.4, 55)
for r in cols:
    for (y0, y1), q in zip(rows, (2, 2, 1)):
        d.win(X(r), 1.45, y0, y1, 1 if y1 < 17 else 0, 0, "sash")
for r in (67.9, 71.2):
    for (y0, y1), q in zip(rows, (2, 1, 1)):
        d.win(X(r), 1.1, y0 - .5, y1 - .8, 1, 0, "sash")
    d.quad("iron", X(r) - .5, X(r) + .5, 1.2, 5.8, .03, True)
    d.archwin(X(r), 1.0, 22.9, 24.0, 1, 0, "sash", None, d=-.25, steps=4)
for s0, s1 in ((0, X(56.6)), (X(56.6), X(65.6)), (X(65.6), L)):
    e = .5 if s1 == X(65.6) else 0
    d.cornice(S, s0, s1, C0, C1, 1.1 + e * .4, 2.2)
d.box(S, X(12), L, 7.6, 8.1, 0, .3)
for k, r in enumerate((4.2, 7.6, 11.1, *cols)):
    dormer(d, X(r), 2.0, 22.9, 25.0, S, k % 2 == 0, .75, bar=None)
# The arch over Air Street with its loggia.
mid = X(7.4)
d.quad(D, X(3.05), X(11.7), 7.9, 15.9, .03)
d.quad("iron", X(3.2), X(11.5), 14.6, 15.8, .06)
for r in (4.35, 6.1, 9.2, 10.45):
    d.column(S, X(r), 8.0, 15.9, .5, .15, 5)
d.box(S, X(2.9), X(11.9), 7.5, 8.0, 0, .35)
d.arc(D, mid, 5.3, 0, 5.9, .03, 7, .9)
d.arc("iron", mid, 5.3, DEEP, 5.9, .06, 7)
for r, w in ((3.9, 1.6), (11.0, 1.6)):
    d.arc(D, X(r), w, 0, 4.3, .03, 6, .3)
    d.arc("iron", X(r), w, DEEP, 4.3, .06, 6)
for k in range(9):
    t = np.pi * (k + .5) / 9
    p = lambda r_, e: (r_ * np.cos(t + e), 3.25 + r_ * np.sin(t + e))
    d.shape(S, mid, s.Polygon([p(2.7, -.13), p(3.5, -.13), p(3.5, .13), p(2.7, .13)]), .05)
# Shops and the windows above them.
groups = ((13.3, 20.2), (21, 26.8), (28, 34), (35.3, 41.4), (42.6, 48.7), (50, 56.1))
for i, (r0, r1) in enumerate(groups):
    s0, s1 = X(r0), X(r1)
    if i == 0:
        d.shop(s0, X(56.1), 3.75, 9, (1, 4, 7), "iron")
    d.quad("glass", s0, s1, 4.75, 7.1)
    d.quad("sash", s0, s1, 6.2, 6.28, .055)
    for q in range(1, 6):
        e = .16 if q % 2 == 0 else .04
        x = s0 + (s1 - s0) * q / 6
        d.quad("sash", x - e, x + e, 4.75, 7.1, .055, True)
    d.rail("iron", s0, s1, 4.6, 5.5, .14, 2.4)
    if i < 2:
        f, o = d.one((s0 + s1) / 2)
        h.f = f
        d.awning("awn", s0, s1, 3.9, 3.1, 1.3, .15)
for r in (12.75, 20.6, 27.4, 34.65, 42, 49.35, 56.5):
    c = X(r)
    d.box(S, c - .4, c + .4, 0, 7.6, 0, .13, (1, 3, 5))
d.word("CAFE ROYAL", X(31), 3.2, 3.98, 4.35, .03, "iron", .18)
d.word("FANATICS COLLECTIBLES", X(45.6), 6.2, 3.95, 4.37, .03, "iron", .18)
# The rich bay with two columns.
m = X(61)
d.box(S, X(56.8), X(65.4), 8.1, C0, 0, .15, (0, 1))
d.quad(D, X(58.0), X(64), 8.3, 18.2, .18)
for r in (58.5, 63.6):
    d.column(S, X(r), 8.2, 18.2, .5, .35, 5)
for q in (-.85, .85):
    d.win(m + q, 1.45, 9.4, 13.3, 1, 2, "sash", d=.21)
    d.win(m + q, 1.1, 15.4, 16.8, 1, 1, "sash", d=.21)
d.seg(S, m, 4.4, 14.1, .9, .5, .15, .6, 5)
d.rail("iron", m - 2.2, m + 2.2, 8.3, 9.4, .7, .4, S)
d.shape(D, m, s.Polygon([(3.1 * np.cos(t), 4.2 + 2.9 * np.sin(t)) for t in np.linspace(0, np.pi, 9)]), .03)
d.shape("glass", m, s.Polygon([(2.75 * np.cos(t), 4.3 + 2.5 * np.sin(t)) for t in np.linspace(0, np.pi, 9)]), .06)
for q, t in ((-1.6, 2.0), (-.55, 2.4), (.55, 2.4), (1.6, 2.0)):
    d.quad("sash", m + q - .05, m + q + .05, 4.3, 4.3 + t, .09, True)
d.quad("sash", m - 2.4, m + 2.4, 5.4, 5.48, .09, True)
d.shop(m - 2.75, m + 2.75, 3.6, 3, (1,), "iron")
f, o = d.one(m)
f.box(S, m - o - 4.4, m - o + 4.4, C1, 25.3, -2, .1, (0, 4))
f.box(S, m - o - 4.6, m - o + 4.6, 25.3, 25.8, -2, .35, (4,))
d.shape(D, m, s.Point(0, 23.9).buffer(1.0, quad_segs=3), .13)
d.shape("glass", m, s.Point(0, 23.9).buffer(.75, quad_segs=3), .16)
for q in ():
    _bumps(f, S, m - o + q, 24.0 - abs(q) * .1, .35, .1, .15, 5)
# The back in Glasshouse Street.
A = lambda r: float(np.interp(r, (6.8, 40, 99.5), (0, 36.2, a.L)))
bands = ((9, 11.2), (13.1, 15.3), (17.1, 18.6))
for r, w in ((8, .9), (10.2, 1), (11, .9), (12.3, 1), (16.5, .9), (19, 1.2), (21.1, 1.2), (23.4, 1.2), (25.6, .8), (28, 1.6), (31.2, 1.2), (34.7, 1.3), (39.7, 1.5),
             (41.4, 1.6), (44.7, 1.4), (47, 2), (50.3, .8), (52, 1.3), (55.1, 1.6), (58.1, 1.9)):
    for y0, y1 in bands:
        a.win(A(r), w, y0, y1, 1 if r > 39 and w > 1.25 else 0, 0, "sash")
for r, hood in ((61.8, 0), (64.6, 1), (66.6, 0), (71.1, 2), (73.2, 2), (78, 0), (80.6, 1), (83.4, 0), (88.2, 2), (90, 2), (95.9, 0), (96.9, 0)):
    for y0, y1 in bands:
        a.win(A(r), 1.25 if r < 95 else .8, y0, y1, 1 if y1 < 12 else 0, 0, "sash")
    for y0, y1 in ((1.0, 3.0), (4.5, 6.2)):
        a.win(A(r), 1.25 if r < 95 else .8, y0, y1, 0, 0)
    if hood:
        a.box(S, A(r) - 1.05, A(r) + 1.05, 15.7, 16.2, 0, .5, (1, 3, 5))
for r0, r1 in ((70, 74.4), (87.2, 91)):
    a.box(S, A(r0), A(r1), 7.3, 8.8, 0, .7)
a.box(S, A(14), a.L, 7.6, 8.1, 0, .35)
a.cornice(S, 0, a.L, C0, C1, 1.0, 2.6)
a.box(S, 0, a.L, C1, C1 + .9, -.35, 0)
for r, w in ((21.6, 2.3), (25.6, 3.3), (29.6, 2.3)):
    a.arc(D, A(r), w, 0, 6.4, .03, 6, .35)
    a.arc("iron", A(r), w, 0, 6.4, .06, 6)
    a.win(A(r), w - .3, 1.0, 3.3, 2, 0, "gold", d=.09)
    a.win(A(r), w - .5, 3.8, 5.1, 2, 0, "iron", d=.09)
a.quad("iron", 0, A(12.8), 0, 4.2, .03)
for r in (9.3, 12.6):
    a.column(S, A(r), 0, 4.2, .35, -.2, 5)
for r, w in ((16.6, 1.5), (34.4, 2), (61.9, 1.9), (73, 1.6)):
    a.quad("iron", A(r) - w / 2, A(r) + w / 2, 0, 3.4, .1, True)
for r in (16.6, 34.6):
    a.win(A(r), 1.0, 5.3, 6.5, 1, 1, "sash")
for r0, r1, n in ((39, 42.8, 3), (43.3, 45.6, 2), (51, 53.3, 2), (53.9, 56, 2), (56.5, 59, 2)):
    a.win((A(r0) + A(r1)) / 2, A(r1) - A(r0), 5.0, 7.1, n - 1, 1)
a.shop(A(39), A(59), 3.9, 7, (3,), "iron")
a.shape(D, A(48.5), s.Polygon([(2.0 * np.cos(t), 5.1 + 1.9 * np.sin(t)) for t in np.linspace(0, np.pi, 8)]), .03)
a.shape("glass", A(48.5), s.Polygon([(1.6 * np.cos(t), 5.2 + 1.45 * np.sin(t)) for t in np.linspace(0, np.pi, 8)]), .06)
for r in (46.6, 50.5):
    a.column(S, A(r), 0, 4.6, .3, -.16, 5)
# The side in Air Street with the hotel doors.
Z = lambda r: float(np.interp(r, (4.7, 37.6), (0, b.L)))
bz = ((8.9, 10.5), (12, 14.1), (16.1, 17.7))
for r, w, hood in ((7, 1.1, 1), (9.3, .75, 0), (10.8, .75, 0), (14, 1.3, 1), (17.3, 1.3, 0), (20.9, 1.35, 1), (24.6, 1.35, 0), (28.6, 1.35, 1), (33.2, .8, 0), (35.3, .8, 0)):
    for y0, y1 in bz:
        b.win(Z(r), w, y0, y1, 1 if w > 1 and y1 < 17 else 0, 0, "sash")
    if hood:
        b.box(S, Z(r) - 1.15, Z(r) + 1.15, 14.9, 15.4, 0, .5, (1, 3, 5))
        b.quad(D, Z(r) - .9, Z(r) + .9, 8.2, 14.9, .015)
for r in (7, 9.3, 10.8, 33.5, 35.6):
    b.win(Z(r), .9, 1.1, 2.7, 0, 0)
    b.win(Z(r), .9, 4.0, 5.7, 0, 0)
for i, r in enumerate((13.8, 17.2, 20.9, 24.8, 29.1)):
    w = 2.15
    b.arc("iron", Z(r), w, 0, 5.9, .06, 6)
    b.win(Z(r), 1.3, .2, 2.5, 1, 0, "iron", glass="gold" if i in (1, 2, 3) else "glass", d=.09)
    b.win(Z(r), 1.6, 4.1, 4.9, 0, 0, "iron", d=.09)
    b.box(S, Z(r) - .17, Z(r) + .17, 6.0, 7.3, 0, .14, (0, 1))
    if i in (1, 2, 3):
        b.box("iron", Z(r) - 1.2, Z(r) + 1.2, 4.3, 4.45, .05, 1.3, (1, 4))
b.quad(D, 0, b.L, 0, .95, .02)
b.box(S, 0, b.L, 7.3, 8.1, 0, .35)
b.cornice(S, 0, b.L, C0 - 1, C1, 1.0)
b.box(S, 0, b.L, C1, C1 + .9, -.35, 0)
# Cornices alone run on round the parts without a picture.
for r in (pic, fo, c_):
    r.cornice(S, 0, r.L, C0, C1, .8)
h.ground(S, 4.6)
h.walls(S, h.W, 4.6, C1, "slate")
h.walls("slate", h.W.buffer(-1.5, join_style="mitre"), C1, 28.6, "slate")
h.done()
