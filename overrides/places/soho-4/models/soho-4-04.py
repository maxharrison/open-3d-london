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


S, D, R, B, GR = "stone", "shade", "stone:red", "brick", "green"
h = Block2("04", {S: (0xd0c6b4, 0, .8), D: (0x9c9284, 0, .9), R: (0x6a3a30, 0, .7), B: (0x7f4f46, 0, .9), GR: (0x5fa37e, 0, .7), "wood": (0xa07c58, 0, .7)}, [0, 1, 2, 3, 4, 6, 7, 8, 9, 13])
h.keep = (GR,)
a, e, k = h.run(0, 13, 9, 8, 7), h.run(1, 0), h.run(4, 3)
L = a.L
# The green dome on the corner.
f, o = a.one(1.9)
mid = f.a + f.along * 1.5 - f.out * 1.25
rad, N = 2.35, 8
ring = lambda r: [tuple(mid + r * np.array([np.cos(t), np.sin(t)])) for t in -np.arange(N + 1) * 2 * np.pi / N]
T = Run(h, [q for q in ring(rad)[::-1]], 0)
if (T.fr[0].out @ (T.fr[0].a - mid)) < 0:
    T = Run(h, ring(rad), 0)
T.quad(S, 0, T.L, 11, 24.6, 0)
for i in range(N):
    c = T.L * (i + .5) / N
    fr = T.fr[i]
    if fr.out @ f.out > -.2 or fr.out @ e.fr[0].out > .3:
        for y0, y1 in ((11.3, 13), (15, 17.2), (19.3, 20.6)):
            T.win(c, .85, y0, y1, 1, 1, "sash", hs=.5)
        T.shape("glass", c, s.Point(0, 22.5).buffer(.33, quad_segs=2), .05)
    T.box(S, T.cum[i] - .17, T.cum[i] + .17, 11.2, 17.9, 0, .25, (0, 1, 3, 5))
for y0, y1, o_ in ((17.9, 18.5, .5), (21.1, 21.4, .25), (24.2, 24.8, .4)):
    T.box(S, 0, T.L, y0, y1, 0, o_, (1, 3, 5))
g = Front(h.m, mid, mid + np.array([1.0, 0]), inside=mid + np.array([0, 1.0]))
g.lathe(GR, 0, 0, [(2.45, 24.8), (2.2, 26), (1.4, 27.1), (0, 27.6)], 10)
# Red stone arches below the corner.
E0, E1 = 3.9, 10.0
a.quad(R, 0, E1, 4.9, 10.0, .02)
e.quad(R, 0, e.L, DEEP, 10.0, .02)
for r, s0, s1 in ((a, 0, E1), (e, 0, e.L)):
    r.cornice(R, s0, s1, 10.0, 11.0, .6)
a.archwin(1.95, 2.3, 6.1, 9.0, 2, 2, back=D, grow=.22, d=.04)
a.archwin(7.0, 3.5, 5.9, 9.5, 3, 2, back=D, grow=.3, d=.04, steps=8)
a.rail("iron", 5.3, 8.7, 6.0, 6.8, .2, .35)
for q in (5.1, 8.9):
    a.shape(S, q, s.Point(0, 9.1).buffer(.42, quad_segs=2).difference(s.Point(0, 9.1).buffer(.24, quad_segs=2)), .1)
e.archwin(e.L / 2, 2.2, 6.1, 9.0, 2, 2, back=D, grow=.22, d=.04)
for s0, s1 in ((.05, .5), (3.4, 4.6), (9.2, E1)):
    a.box(R, s0, s1, 0, 10, 0, .12, (1,))
    for i in range(1, 11, 3):
        a.quad(D, s0, s1, i * .92, i * .92 + .05, .135)
a.shop(.55, 3.35, 3.9, 1, (), "iron")
a.shop(4.65, 9.15, 3.9, 3, (1,), "iron")
a.quad("iron", .5, 3.4, 3.9, 4.95, .05)
a.quad("iron", 4.6, 9.2, 3.9, 4.95, .05)
a.word("CALVIN KLEIN", 6.9, 3.4, 4.2, 4.62, .06, "sash", .18)
# The bay with the pediment.
for s0, s1 in ((3.9, 5.1), (8.8, 10.0)):
    a.box(S, s0, s1, 11, 17.8, 0, .3, (0, 1))
    for i in range(5):
        a.quad(D, s0, s1, 11.9 + i * 1.3, 12.0 + i * 1.3, .32)
for y0, y1 in ((11.3, 13.1), (14.9, 17.0)):
    a.win(7.0, 1.3, y0, y1, 2, 2, "sash", None, D)
    for q in (-1.25, 1.25):
        a.win(7 + q, .6, y0, y1, 0, 1, "sash")
a.rail("iron", 5.5, 8.5, 14.1, 15.0, .6, .3, S)
a.cornice(S, 3.9, E1, 17.8, 18.6, .6, .6)
a.tri(S, 7.0, 6.9, 18.6, 2.3, 0, .55)
a.tri(D, 7.0, 4.8, 18.85, 1.55, .5, .57)
f7, o7 = a.one(7)
for q, r_ in ((0, .5),):
    _bumps(f7, S, 7 - o7 + q, 19.35, r_, .57, .15, 5)
# The long part: the same windows repeated.
n = 15
step = (L - E1) / n
cs = [E1 + (i + .5) * step for i in range(n)]
for i, c in enumerate(cs):
    for y0, y1, v, r in ((11.2, 13.1, 1, 2), (14.9, 17.0, 1, 2), (19.1, 20.4, 1, 1)):
        a.win(c, 1.25, y0, y1, 1, 1 if y1 < 15 else 0, "sash")
    a.box(S, c - .85, c + .85, 13.5, 13.75, 0, .22, (1, 3, 5))
    a.win(c, 2.25, 6.3, 9.0, 1, 1, "iron", hs=.7)
    if i % 2 == 0:
        dormer(a, c, 1.5, 21.6, 23.2, S, True, .45)
a.cornice(S, E1, L, 17.8, 18.6, .6, 1.4)
a.box(S, E1, L, 9.3, 9.7, 0, .3)
a.rail("iron", E1, L, 10.3, 11.3, .5, 1.1, S)
a.box(S, E1, L, 20.8, 21.0, 0, .15)
a.box(S, 4.2, L, 21.6, 21.8, -.3, .1)
a.quad(D, 4.2, L, 21.0, 21.6, -.1)
m = 30
for i in range(m):
    c = 4.2 + (i + .5) * (L - 4.2) / m
    a.quad(S, c - .25, c + .25, 21.0, 21.6, .03, True)
# Shops, from the picture with the scaffolding.
U = lambda r: E1 + (r - 11.8) * (L - E1) / (54.5 - 11.8)
for r0, r1, n_, d_ in ((12.1, 17.9, 3, (0,)), (18.5, 24.5, 3, (1,)), (25.2, 31.4, 3, ()), (31.9, 42.6, 5, (2,)), (44.2, 48.5, 2, ()), (49.8, 52.6, 1, ())):
    if r0 == 12.1:
        a.shop(U(r0), U(52.6), 4.4, 12, (0, 3, 7, 10), "iron")
    a.quad(S, U(r0) - .75, U(r0) - .05, 0, 5.3, .05)
    a.quad("iron", U(r0), U(r1), 4.4, 5.3, .03)
# The back in Kingly Street: red brick over stone.
V = lambda r: r - 2
K = k.L
k.quad(S, 0, K, DEEP, 8.3, .02)
k.quad(B, 0, K, 8.3, 23.0, .02)
k.cornice(S, 0, K, 7.3, 8.3, .3)
k.cornice(S, 0, K, 22.6, 23.4, .4)
rows = [8.9 + 2.85 * i for i in range(5)]
for c in (48.2, 53):
    for y in rows:
        k.win(V(c), 2.1, y, y + 1.6, 1, 1, "sash", None, None, d=.05)
small = [V(r) for r in (39.7, 41.1, 42.6, 37.9, 36.7, 35.2, 33.2, 31)]
small += [q for q in np.arange(2.6, 27.5, 3.0)]
for c in small:
    for y in rows:
        if c > 28:
            k.quad("sash", c - .48, c + .48, y - .08, y + 1.53, .04, True)
        k.win(c, .8, y, y + 1.45, 0, 0, d=.06)
for y in (3.7, 6.6, 9.6, 12.5, 15.4, 18.3):
    k.win(V(45), 1.05, y, y + 1.5, 1, 1, "sash", None, None, d=.16 if y < 8 else .05)
for r0, r1 in ((43.8, 46.6), (38, 39.2), (54.7, 56.9), (30.5, 34.4)):
    k.box(S, V(r0), V(r1), 0, 7.3, .0, .13, (1,))
    for i in range(1, 9, 3):
        k.quad(D, V(r0), V(r1), i * .8, i * .8 + .06, .145)
k.quad("iron", V(44.3), V(46.2), 0, 2.5, .15)
k.quad("glass", V(44.5), V(45.2), .9, 2.3, .17)
k.quad("sash", V(39.3), V(43.5), 4.5, 6.3, .04)
k.quad("sash", V(46.8), V(54.5), 4.7, 6.9, .04)
for i in range(4):
    k.win(V(39.9 + i * 1.03), .85, 4.6, 6.2, 1, 1, "sash", d=.06, hs=.6)
for i in range(6):
    k.win(V(47.45 + i * 1.27), 1.05, 4.8, 6.8, 1, 1, "sash", d=.06, hs=.6)
k.quad(D, V(39.3), V(43.5), 0, 3.7, .04)
k.quad("iron", V(41.8), V(43.3), 0, 3.0, .06)
k.quad("iron", V(46.8), V(54.5), .2, 3.9, .04)
for r in (41.5, 46.9, 49.2, 51.6, 54.2):
    k.column(S, V(r), 0, 3.9, .28, -.16, 4, False)
k.box(S, V(39.3), V(54.5), 3.9, 4.5, 0, .13)
k.rail("iron", V(46.8), V(56.8), .1, 1.2, .14, .4)
h.ground(S, 5.6)
front = a.area(-3, L + 9, -3, 15)
rear = k.area(-3, K + 3, -3, 14)
for shape, y, w in ((h.W.intersection(front), 21.0, S), (h.W.intersection(rear).difference(front), 23.4, S),
                    (h.W.difference(front).difference(rear), 12.0, S)):
    h.walls(w, shape.buffer(-.001).buffer(.001, join_style="mitre"), 5.6, y, "slate")
h.walls("slate", h.W.intersection(a.area(4.6, L - .3, 1.1, 13.5)), 21.0, 24.2, "slate")
h.walls("slate", h.W.intersection(k.area(1, K - 1, 1.3, 13)), 23.4, 26.7, "slate")
h.done()
