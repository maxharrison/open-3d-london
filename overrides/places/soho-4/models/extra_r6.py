"""Additions to block.py for rich fronts: bay windows, stone mullions, curved gables and hanging signs."""
from block import *


def ell(c, half, h0, spring, top, n=8):
    """An opening with a round or flattened head."""
    t = np.linspace(0, np.pi, n + 1)
    return s.Polygon([(c - half, h0), (c + half, h0), *zip(c + half * np.cos(t), spring + (top - spring) * np.sin(t))])


class Big(Block):
    def __init__(self, key, mats, views, H):
        """views: (left, right, ground, metres for one pixel up) of each front."""
        super().__init__(key, mats, [(a, b, y, y - H / k) for a, b, y, k in views], H)

    def sign(self, word, x0, x1, h0, h1, d, name="sash", thick=.15):
        """Letters keep their shape, also when they are small."""
        shape = letters.text(word, x0, x1, h0, h1, thick)
        high = shape.bounds[3] - shape.bounds[1]
        if high < .18:
            print(f"NOT LEGIBLE: {word} is {high:.2f} m high")
        self.f.relief(name, shape.simplify(.065 * high), d + .015, d + .015, "none")

    def pane(self, w, frame, edge=.08, rows=(.5,), d=.02, glass="glass", bar=.07):
        """A flat window for narrow places: a pale plane with glass on it."""
        x0, h0, x1, h1 = w.bounds
        self.flat(frame, w.buffer(edge, join_style="mitre"), d)
        cuts = [h0, *(h0 + (h1 - h0) * q for q in rows), h1]
        for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
            self.flat(glass, s.box(x0, a + (bar / 2 if k else 0), x1, b - (bar / 2 if k < len(cuts) - 2 else 0)), d + .01)

    def slab(self, d0, d1):
        f = self.f
        far = lambda q, d: f.a + f.along * q - f.out * (d - IN)
        return self.plan.intersection(s.Polygon([far(-60, d0), far(90, d0), far(90, d1), far(-60, d1)]))

    def step(self, back):
        """Go on with a front that lies further back."""
        f = self.f
        c = f.a - f.out * 9
        self.f = Front(self.m, f.a - f.out * back, f.b - f.out * back, inside=c)
        return self.f

    def mass(self, wall, head, tops, roof="slate", rec=0, room=True, inner="in", floor="slate"):
        """The house behind the fronts. tops: (from the front, to, height). The wall of the upper floors lies rec behind the plan."""
        self.use(0)
        core = self.plan.difference(self.strips(.42 + rec))
        for k, (a, b, h) in enumerate(tops):
            self.prism(wall, self.slab(-1 if k == 0 else a, b).intersection(core), head if room else DEEP, h, roof)
        if not room:
            return
        rooms = self.strips(2.6).intersection(self.plan.buffer(-.14, join_style="mitre")).difference(self.strips(.42))
        low = self.plan.difference(self.strips(.42).union(rooms.buffer(.01, join_style="mitre"))).buffer(-.002).buffer(.002, join_style="mitre")
        self.prism(wall, low, DEEP, head, roof)
        self.prism(inner, rooms.difference(self.plan.buffer(-.17, join_style="mitre")), .04, head)
        f, W = self.f, self.W
        f.box(floor, .1, W - .1, DEEP, .04, -2.5, -.05, (0,))
        f.box(inner, .14, W - .14, .04, head, -2.48, -2.44, (0, 1, 3, 5))
        f.box(inner, .14, W - .14, head - .03, head, -2.48, -.3, (1,))

    def flat(self, name, shape, d=.02):
        self.f.relief(name, shape, d, d, "none")

    def mwin(self, w, wall, xs=(), ys=(), frame="stone", bar=.1, edge=.09, d=-.16, sub=None, thin="sash", glass="glass", lift=.06):
        """A window with thick mullions at the fractions xs and ys, and thin bars sub = (columns, rows)."""
        f = self.f
        x0, h0, x1, h1 = w.bounds
        f.reveal(wall, w, d, 0)
        self.flat(glass, w, d)
        if sub:
            for k in range(1, sub[0]):
                c = x0 + (x1 - x0) * k / sub[0]
                self.flat(thin, s.box(c - .015, h0, c + .015, h1).intersection(w), d + .02)
            for k in range(1, sub[1]):
                c = h0 + (h1 - h0) * k / sub[1]
                self.flat(thin, s.box(x0, c - .015, x1, c + .015).intersection(w), d + .02)
        if edge:
            self.flat(frame, w.difference(w.buffer(-edge, join_style="mitre")), d + lift)
        for q in xs:
            c = x0 + (x1 - x0) * q
            self.flat(frame, s.box(c - bar / 2, h0, c + bar / 2, h1).intersection(w), d + lift)
        for q in ys:
            c = h0 + (h1 - h0) * q
            self.flat(frame, s.box(x0, c - bar / 2, x1, c + bar / 2).intersection(w), d + lift)

    def quoin(self, w, name="stone", t=.13, long=.13, n=5, top=.2, d=.025, sill=.12):
        """A pale frame round a window with toothed sides."""
        x0, h0, x1, h1 = w.bounds
        self.flat(name, s.box(x0 - t, h0 - sill, x1 + t, h1 + top).difference(w), d)
        for k in range(0, n, 2):
            a, b = h0 + (h1 - h0) * k / n, h0 + (h1 - h0) * (k + 1) / n
            self.flat(name, s.box(x0 - t - long, a, x0 - t, b), d)
            self.flat(name, s.box(x1 + t, a, x1 + t + long, b), d)

    def point(self, q, d):
        return self.f.a + self.f.along * q + self.f.out * d

    def facets(self, pts):
        inside = self.point(np.mean([p[0] for p in pts]), -3)
        P = [self.point(*p) for p in pts]
        return [Front(self.m, a, b, inside=inside) for a, b in zip(P, P[1:])]

    def on(self, g, draw):
        """Draw on another front."""
        old = self.f, self.W
        self.f, self.W = g, g.length
        draw(g, g.length)
        self.f, self.W = old

    def tray(self, name, pts, h0, h1, grow=0., under=True, top=None):
        """A slab on the plan of a bay."""
        p = s.Polygon([(pts[0][0], -.1), *pts, (pts[-1][0], -.1)]).buffer(grow, join_style="mitre")
        p = p.intersection(s.box(-.0, -.1, self.W, 9))
        ring = [tuple(self.point(*q)) for q in list(p.exterior.coords)[:-1]]
        self.m.prism(name, ring, h0, h1, top)
        if under:
            P = s.Polygon(ring)
            self.m.add(name, [[(q[0], h0, -q[1]) for q in list(s.geometry.polygon.orient(t, -1).exterior.coords)[:3]]
                              for t in s.get_parts(s.constrained_delaunay_triangles(P))])

    def bay(self, pts, wall, h0, h1, rows, draw, side=.16):
        """The walls of a bay. rows: the lower and upper edge of the windows. draw(window, facet number, row)."""
        gs = self.facets(pts)
        for k, g in enumerate(gs):
            def one(g, L, k=k):
                holes = [s.box(side, a, L - side, b) for a, b in rows] if L > 2.6 * side else []
                self.flat(wall, s.box(0, h0, L, h1).difference(s.union_all(holes if k == 1 else [])), 0)
                for r, w in enumerate(holes):
                    draw(w, k, r)
            self.on(g, one)
        return gs

    def panel(self, name, shape, d0, d1):
        """A free standing wall with a back."""
        f = self.f
        f.relief(name, shape, d0, d1)
        for p in s.get_parts(s.constrained_delaunay_triangles(shape)):
            t = f.map(np.array(s.geometry.polygon.orient(p).exterior.coords)[:3], d0)
            f.m.add(name, [t if f.flip else t[::-1]])

    def pitch(self, wall, roof, s0, s1, h0, rise, d0, d1, peak=.5):
        """A pointed gable with its roof behind it."""
        f, c = self.f, s0 + (s1 - s0) * peak
        self.flat(wall, s.Polygon([(s0, h0), (s1, h0), (c, h0 + rise)]), d1)
        A, B, C, D, E, F = (f.at(*q) for q in ((s0, h0, d1), (c, h0 + rise, d1), (s1, h0, d1), (s0, h0, d0), (c, h0 + rise, d0), (s1, h0, d0)))
        t = [[A, B, E], [A, E, D], [B, C, F], [B, F, E]]
        f.m.add(roof, [q if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else q[::-1] for q in map(np.array, t)])
        back = np.array([D, E, F])
        f.m.add(wall, [back if np.dot(np.cross(back[1] - back[0], back[2] - back[0]), f.normal) < 0 else back[::-1]])

    def blade(self, c, d0, d1, h0, h1, board, draw, t=.05):
        """A sign that stands out from the wall. draw(front, length) runs for both sides."""
        self.f.box(board, c - t, c + t, h0, h1, d0, d1, (9,))
        self.f.box("iron", c - .02, c + .02, h1, h1 + .04, 0, d1, (9,))
        for a, b in (((c + t, d1), (c + t, d0)), ((c - t, d0), (c - t, d1))):
            g = Front(self.m, self.point(*a), self.point(*b), inside=self.point(c, d0))
            self.on(g, draw)

    def pipe(self, px, h0, h1, d=.07):
        x = self.X(px)
        self.f.box("iron", x - .04, x + .04, h0, h1, 0, d)
