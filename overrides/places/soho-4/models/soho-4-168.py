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


S, D, B, BF = "stone", "shade", "brick", "brick:buff"
h = Block2("168", {S: (0xc4b5a1, 0, .8), D: (0x94877a, 0, .9), B: (0x754a40, 0, .9), BF: (0xa39578, 0, .9), "wood": (0x9a7250, 0, .7),
                   "green": (0x0f4a3c, 0, .8)}, [0, 1, 2, 4, 5, 6, 7, 11])
h.keep = ("green",)
a, p, ch, k = h.run(11, 7), h.run(6, 5), h.run(5, 4), h.run(1, 0)
Y = 1.1
X = lambda r: (r - 2.6) * a.L / 48.8
x0 = X(15.2)
# Main part: single and triple windows.
for r in (16.9, 22.8, 25.2, 31.3, 33.5, 40.8, 43.3, 50.3):
    for y0, y1 in ((9.5, 10.9), (12.4, 14.2), (15.6, 17.3)):
        a.win(X(r), 1.15, y0, y1, 1, 0)
    a.box(S, X(r) - .95, X(r) + .95, 11.5, 11.75, 0, .25, (1, 3, 5))
for r in (19.75, 27.9, 37, 47.35):
    c = X(r)
    a.quad(D, c - 1.75, c + 1.75, 9.45, 18.05, .03, True)
    for y0, y1 in ((9.5, 11.0), (12.4, 14.3), (15.6, 17.9)):
        a.win(c, 1.2, y0, y1, 1, 0, d=.055)
        for q in (-1.3, 1.3):
            a.win(c + q, .55, y0, y1, 0, 0, d=.055)
    for q in (-.82, .82):
        a.box(S, c + q - .12, c + q + .12, 9.5, 17.9, .03, .2, (0, 1, 3, 5))
    a.seg(S, c, 2.5, 11.5, .75, .28, 0, .35, 3)
    a.box(S, c - 1.9, c + 1.9, 11.35, 11.6, 0, .3, (1, 3, 5))
    a.box(S, c - 1.9, c + 1.9, 15.2, 15.45, 0, .3, (1, 3, 5))
    f, o = a.one(c)
    a.box(D, c - 1.6, c + 1.6, 14.55, 15.1, 0, .08, (0, 1, 3, 5))
L = a.L
a.cornice(S, x0, L, 18.4, 19.7, .9, 1.2)
a.box(S, x0, L, 20.45, 20.65, -.3, .05)
a.box(S, x0, L, 19.7, 19.85, -.3, .05)
a.quad(D, x0, L, 19.85, 20.45, -.25)
n = 20
for i in range(n):
    c = x0 + (i + .5) * (L - x0) / n
    a.quad(S, c - .34, c + .34, 19.85, 20.45, -.05, True)
for r in (18.1, 21.5, 29.4, 38.5, 48.8):
    f, o = a.one(X(r))
    c = X(r) - o
    f.box(S, c - .25, c + .25, 19.7, 20.9, -.4, .1, (0, 1, 4, 3, 5))
    f.lathe(S, c, -.15, [(.27, 20.9), (0, 22.0)], 3)
a.cornice(S, x0, L, 8.7, 9.2, .5)
a.rail("iron", x0 + .2, L - .1, 9.2, 10.1, .45, 1.2)
# Shops with wide windows above them.
shops = [(16.1, 23.6, "LACOSTE", 20, 2.3, "green"), (24.9, 32.3, "BOSS", 28.2, 1.3, "iron"), (33.1, 38.4, "", 35.8, 1.3, "iron"),
         (39.5, 44.7, "LEVI'S", 42.1, 2.0, None), (45.7, 51.3, "", 48.5, 2.0, None)]
for r0, r1, word, r, w, aw in shops:
    s0, s1 = X(r0), X(r1)
    if r0 == 16.1:
        a.shop(s0, L - .1, 4.0, 11, (1, 4, 6, 8, 10), "iron")
    a.win((s0 + s1) / 2, s1 - s0, 5.45, 7.95, 0, 0)
    c = (s0 + s1) / 2
    for q in (-.22, .22):
        x = c + q * (s1 - s0)
        x = min(max(x, s0 + .08), s1 - .08)
        a.quad("iron", x - .08, x + .08, 5.45, 7.95, .055, True)
    if r0 > 24 and r0 < 42 and r0 != 33.1:
        a.seg("iron", c, (s1 - s0) * .44, 6.7, 1.2, .1, .055, .055, 4)
    if word:
        a.word(word, X(r), w, 4.35, 4.75, .03, "iron", .2)
    if aw:
        a.awning(aw, s0 - .05, s1 + .05, 4.05, 3.2, .95, .15)
for r in (15.65, 24.25, 32.7, 38.95, 45.2, 51.3):
    c = min(X(r), L - .35)
    a.box(S, c - .32, c + .32, 0, 4.1, 0, .1, (0, 1, 3, 5))
    a.box(S, c - .28, c + .28, 5.2, 8.7, 0, .14, (0, 1, 3, 5))
a.box(S, x0, L, 5.0, 5.25, 0, .14, (3, 5))
# The gabled part at the left.
G0, G1 = 0.05, x0 - .15
m = (G0 + G1) / 2
tl, tr = X(4.15), X(13.45)
for c in (tl, tr):
    a.archwin(c, 1.5, 5.6, 7.2, 1, 1, back=D, grow=.25)
    a.win(c, 2.2, 9.6, 10.6, 3, 1, S)
    a.win(c, 2.2, 12.9, 13.9, 3, 1, S)
    for q in (-.72, 0, .72):
        a.archwin(c + q, .5, 15.5, 17.0, 0, 0, back=None, steps=3)
    a.box(S, c - 1.35, c + 1.35, 12.0, 12.7, 0, .3)
    a.box(S, c - 1.35, c + 1.35, 8.7, 9.4, 0, .3)
    a.box(S, c - 1.3, c + 1.3, 4.8, 5.45, 0, .14)
    f, o = a.one(c)
    f.box(S, c - o - .85, c - o + .85, 18.8, 21.6, -1.6, 0, (0, 4))
    a.archwin(c, .8, 19.1, 20.4, 0, 1, back=D, grow=.2, steps=4)
    a.seg(S, c, 2.1, 21.6, .8, .7, -1.6, .15, 3)
    for q in (-1.25, 1.25):
        f.box(S, c - o + q - .14, c - o + q + .14, 18.8, 20.9, -.5, .05, (0, 4))
for i in range(5):
    c = X(6.75 + i * 1.18)
    a.win(c, 1.0, 5.6, 7.0, 1, 0)
    a.arc(D, c, 1.1, 8.9, 11.1, .03, 5)
    a.win(c, .95, 8.9, 10.2, 1, 0, d=.06)
    a.win(c, 1.0, 12.5, 13.3, 1, 0)
for i in range(6):
    c = X(6.5 + i * .8 + .3 * (i // 2))
    a.archwin(c, .5, 15.1, 16.5, 0, 0, back=None, steps=3)
for i in range(6):
    a.quad(S, X(6.15 + i * 1.18) - .1, X(6.15 + i * 1.18) + .1, 8.9, 11, .15)
g0, g1 = X(6.0), X(12.1)
a.rail("iron", g0, g1, 8.9, 9.7, .5, .4, S)
a.box(S, g0, g1, 12.0, 12.45, 0, .35)
a.box(S, g0, g1, 4.8, 5.45, 0, .14)
for y, o_ in ((7.9, .3), (11.3, .4), (14.4, .45), (18.0, .5)):
    a.box(S, 0, x0, y, y + .3, 0, o_, (3,))
gc = X(9.1)
f, o = a.one(gc)
f.box(S, gc - o - 2.0, gc - o + 2.0, 18.3, 21.9, -2, 0, (0, 4))
a.seg(S, gc, 3.6, 21.9, 1.35, 1.3, -2, .25, 5)
a.quad(D, gc - 1.15, gc + 1.15, 19.0, 20.5, .03, True)
for i in range(4):
    a.win(gc - .84 + i * .56, .44, 19.1, 20.4, 0, 1, d=.055)
f.lathe(S, gc - o, -.5, [(.2, 23.1), (.2, 23.6), (0, 24.1)], 4)
a.box(S, 0, X(3.1), 0, 4.7, 0, .1)
a.shop(X(3.9), X(14.7), 3.45, 5, (2,), "iron")
for r in (7.65, 10.3):
    a.quad(S, X(r) - .2, X(r) + .2, 0, 3.45, .03, True)
a.quad("green", X(3.15), X(3.85), 0, 2.6, .03)
a.word("GANT", X(8.7), 1.9, 3.75, 4.1, .03, "iron", .2)
# The corner at Tenison Court.
yy = 1.06
W_ = p.L
cs = (W_ * .17, W_ * .5, W_ * .83)
corner_house(p, yy, cs, 1.1, None, None, gable=(W_ / 2, 3.2))
c = ch.L / 2
for y0, y1 in ((9.25, 10.9), (12.5, 14.2), (15.9, 17.3)):
    ch.win(c, 1.5, y0 * yy, y1 * yy, 1, 1, "iron", None, None, hs=.68)
ch.win(c, 1.5, 20.1 * yy, 21.3 * yy, 2, 1, back=D)
for y0, y1, o_, t in ((8.3, 8.95, .55, .7), (18.1, 19.7, 1.0, .75), (21.7, 22.2, .3, 0)):
    ch.cornice(S, 0, ch.L, y0 * yy, y1 * yy, o_, t)
for r, cc, w in [(p, q, 1.85) for q in cs] + [(ch, c, 2.3)]:
    r.win(cc, w, 5.7, 8.2, 1, 1, hs=.72)
    r.rail("iron", cc - w / 2, cc + w / 2, 5.7, 6.3, .1, 1.2)
ch.box(S, 0, ch.L, 5.3, 5.55, 0, .14)
p.shop(.5, W_ - .5, 4.3, 3, (), "iron")
ch.shop(.5, ch.L - .5, 4.3, 1, (0,), "iron")
# The back in Kingly Street: red brick over buff brick.
V = lambda r: r - 2
k.quad(BF, 0, k.L, DEEP, 7.5, .0)
k.quad(B, 0, k.L, 7.9, 18.3, .02)
k.box(S, 0, k.L, 7.5, 7.9, 0, .2)
k.quad(S, 0, k.L, 14.6, 14.85, .035)
k.cornice(S, 0, k.L, 18.3, 19.6, .7)
k.quad(D, 0, k.L, 19.6, 21.4, .02)
rows = ((8.5, 9.9), (11.7, 13.2), (15.1, 16.5))
for r in (13, 17, 21, 29, 30.1, 31.2, 35.7, 37.3, 39.1, 42.2, 53, 57, 61):
    for y0, y1 in rows:
        k.win(V(r), .8, y0, y1, 0, 0, d=.05)
        if 28 < r < 50:
            k.quad(S, V(r) - .5, V(r) + .5, y0 - .1, y1 + .28, .04, True)
for y0, y1 in rows:
    k.win(V(33.2), 1.4, y0, y1, 1, 0, "sash", None, None, d=.05)
    k.quad(S, V(33.2) - .8, V(33.2) + .8, y1, y1 + 1.2 if y1 < 15 else y1 + .3, .04, True)
for r0, r1 in ((25.4, 27.4), (44, 49)):
    k.box(S, V(r0), V(r1), 8.3, 17.9, 0, .9)
    for i in range(3):
        y = 8.9 + i * 3
        k.win((V(r0) + V(r1)) / 2, r1 - r0 - .3, y, y + 1.8, 1 if r1 < 30 else 3, 1, d=.93)
for c, w in ((27.3, .9), (33.2, 1.0), (42.6, .9), (44, .9), (45.4, .9)):
    k.win(V(c), w, 4.9, 6.2, 1, 0, back=S)
for c in (30.3, 37.3):
    k.win(V(c), 2.6, 4.8, 6.3, 2, 1, back=S)
    f, o = k.one(V(c))
    f.lathe("iron", V(c) - o, 0, [(.0, 4.0), (.6, 4.95)], 4, half=True)
    f.lathe("glass", V(c) - o, 0, [(.55, 4.95), (.55, 6.6)], 4, half=True)
for r0, r1 in ((29.1, 31.5), (32.6, 33.9), (35.1, 39)):
    k.quad("iron", V(r0), V(r1), 0, 2.9, .03)
    k.quad(S, V(r0) - .2, V(r1) + .2, 2.9, 3.35, .05)
for c, w, t in ((27.1, 2, 2.8), (44.8, 6.6, 3.4)):
    k.shape(S, V(c), s.Polygon([(-w / 2 - .3, t - .7), (w / 2 + .3, t - .7), (w / 4, t + .35), (-w / 4, t + .35)]), .04)
    k.shape("iron", V(c), s.Polygon([(-w / 2, 0), (w / 2, 0), (w / 2, t - .7), (w / 4, t), (-w / 4, t), (-w / 2, t - .7)]), .07)
for y in (1.2, 2.3):
    for r0, r1 in ((2, 26), (31.6, 32.4), (39.2, 41.2), (48.3, 64)):
        k.quad(B, V(r0), V(r1), y, y + .12, .03)
h.ground(S, 5.1)
pav = p.area(-.1, p.L + 3, -4, 9).union(ch.area(0, ch.L, -2, 7))
h.walls(S, h.W.intersection(pav), 5.1, 23.5, "slate")
rest = h.W.difference(pav.buffer(.001))
h.walls(S, rest, 5.1, 19.7)
back = k.area(-3, k.L + 3, -1, 9)
h.cap("slate", rest, 19.7)
h.walls(D, h.W.intersection(back).difference(pav), 19.7, 21.5, "slate")
h.walls("slate", h.W.buffer(-4.5, join_style="mitre").difference(pav), 19.7, 23.3, "slate")
h.done()
