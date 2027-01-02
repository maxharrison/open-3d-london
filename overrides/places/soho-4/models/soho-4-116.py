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


SILLS = True
S, D = "stone", "shade"
h = Block2("116", {S: (0xc9bba8, 0, .8), D: (0x9d907f, 0, .9), "wood": (0xa89a86, 0, .7), "case": (0xa9c4d4, 0, .6)})
h.keep = ("wood",)
a, ch, fb, side = h.run(1, 0), h.run(2, 1), h.run(4, 3, 2), h.run(11, 10)
cs = (1.55, 4.75, 7.85)
corner_house(a, 1, cs, 1.2, None, None, gable=(4.75, 4.3))
# The long dark windows over the shop, with a railing in front.
for s0, s1 in ((.35, 2.95), (3.45, 6.2), (6.75, 9.3)):
    a.win((s0 + s1) / 2, s1 - s0, 5.5, 7.85, 2, 1, hs=.72)
    a.rail("iron", s0, s1, 5.5, 6.1, .1, .4)
for c in (3.2, 6.47):
    a.box(S, c - .2, c + .2, 5.25, 8.0, 0, .14, (0,))
a.shop(.45, 9.4, 4.25, 3, (), "iron", sill=.25, transom=.99, goods=("case", "wood"), light="case")
a.word("COACH", 4.7, 2.4, 4.42, 4.75, .03, "iron", .2)
for x0, x1 in ((0, .4), (9.5, 10.5)):
    a.box(S, x0, x1, 0, 4.2, 0, .1)
    a.box(S, x0, x1, 4.0, 4.3, 0, .15)
for c in (3.15, 6.35):            # the carved drops between the top windows
    f, o = a.one(c)
    _bumps(f, S, c - o, 17.2, .35, 0, .15, 5)
    _bumps(f, S, c - o, 16.5, .2, 0, .12, 4)
# The cut corner has one window on each floor, a balcony and the door of the shop.
c = ch.L / 2
for y0, y1 in ((9.25, 10.9), (12.5, 14.2), (15.9, 17.3)):
    ch.win(c, 1.1, y0, y1, 1, 1, "iron", S, D, hs=.68)
ch.win(c, 1.5, 5.5, 7.85, 1, 1, hs=.72)
ch.cornice(S, 0, ch.L, 8.3, 8.95, .55, .7)
ch.cornice(S, 0, ch.L, 18.1, 19.7, 1.0, .75)
ch.cornice(S, 0, ch.L, 21.7, 22.2, .3)
ch.box(S, 0, ch.L, 5.0, 5.25, 0, .14)
ch.rail("iron", c - .9, c + .9, 11.7, 12.7, .6, .3, S)
ch.shop(c - .8, c + .8, 3.9, 1, (0,), "iron", transom=.75, light="case")
ch.word("COACH", c, 1.5, 4.42, 4.66, .03, "iron", .2)
fb.cornice(S, 0, fb.L, 18.1, 19.7, .6)
fb.cornice(S, 0, fb.L, 8.3, 8.95, .3)
# The lower wing towards Hamleys: the picture shows its first bay, and that bay is repeated.
for k in range(4):
    c = 1.7 + k * 2.85
    for y0, y1 in ((9.3, 10.3), (12.0, 13.3), (14.9, 16.2)):
        side.win(c, 1.1, y0, y1, 1, 1, "iron", S, D, hs=.68)
    side.win(c, 2.2, 5.8, 7.9, 2, 1, hs=.72)
side.rail("iron", .2, side.L, 9.2, 10.1, .45, .6, S)
side.cornice(S, 0, side.L, 17.4, 18.9, .8, .75)
side.box(S, 0, side.L, 5.0, 5.25, 0, .14)
side.shop(.9, side.L - .6, 4.25, 4, (2,), "iron")
h.ground(S, 5.1)
wing = side.area(0, side.L, -.5, 8)
h.walls(S, h.W.intersection(wing), 5.1, 18.9, "slate")
main = h.W.difference(wing.buffer(.001))
h.walls(S, main, 5.1, 22.2, "slate")
h.walls("slate", main.buffer(-2.5, join_style="mitre"), 22.2, 25.6, "slate")
h.done()
