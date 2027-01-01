"""Helpers for large houses, on top of block.py: everything is in metres along a front, and windows cost few triangles."""
from block import *


def curve(c, half, y0, spring, rise, n=6):
    """An opening with a round or flat arch."""
    t = np.linspace(0, np.pi, n + 1)
    return s.Polygon([(c - half, y0), (c + half, y0), *zip(c + half * np.cos(t), spring + rise * np.sin(t))])


def grid(xs, rows, w):
    return [s.box(x - w / 2, a, x + w / 2, b) for a, b in rows for x in xs]


class Big(Block):
    def __init__(self, key, mats, H):
        j = json.loads((HERE / f"{key}.json").read_text())
        super().__init__(key, mats, [(0, fr["width"], H, 0) for fr in j["fronts"]], H)
        self.rooms = []

    def band_of(self, i, d0, d1, s0=-99, s1=99):
        """The part of the plan between two distances behind front i."""
        f = self.sides[i][0]
        q = lambda t, d: f.a + f.along * t - f.out * (d - IN)
        return self.plan.intersection(s.Polygon([q(s0, d0), q(s1, d0), q(s1, d1), q(s0, d1)]))

    def front(self, p, q):
        """A new wall between two (along, out) points of the front in use."""
        f = self.f
        e = lambda v: f.a + f.along * v[0] + f.out * v[1]
        return Front(self.m, e(p), e(q), inside=self.mid)

    def quad(self, name, pts, want):
        p = np.asarray(pts, float)
        t = np.array([[p[0], p[1], p[2]], [p[0], p[2], p[3]]])
        self.m.add(name, t if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), want) > 0 else t[:, ::-1])

    def room(self, x0, x1, head, deep=2.4, inner="in", floor="slate"):
        """A room behind the front in use. solid() leaves it open."""
        f, k = self.f, .04
        q = lambda t, d: f.a + f.along * t + f.out * d
        self.rooms.append((s.Polygon([q(x0, .5), q(x1, .5), q(x1, -deep), q(x0, -deep)]), head))
        x0, x1, deep, head = x0 + .03, x1 - .03, deep - .03, head - .03
        up, side = np.array([0, 1, 0]), np.array([f.along[0], 0, -f.along[1]])
        P = f.at
        self.quad(inner, [P(x0, k, -deep), P(x1, k, -deep), P(x1, head, -deep), P(x0, head, -deep)], f.normal)
        self.quad(floor, [P(x0, k, -deep), P(x1, k, -deep), P(x1, k, 0), P(x0, k, 0)], up)
        self.quad(inner, [P(x0, head, -deep), P(x1, head, -deep), P(x1, head, -.1), P(x0, head, -.1)], -up)
        self.quad(inner, [P(x0, k, -deep), P(x0, k, -.1), P(x0, head, -.1), P(x0, head, -deep)], side)
        self.quad(inner, [P(x1, k, -deep), P(x1, k, -.1), P(x1, head, -.1), P(x1, head, -deep)], -side)

    def solid(self, parts):
        """parts: (shape, height, wall, roof). Call it after all rooms."""
        core = self.plan.difference(self.strips(.42))
        head = max([r[1] for r in self.rooms], default=0)
        for shape, high, wall, roof in parts:
            p = shape.intersection(core).buffer(-.005).buffer(.005, join_style="mitre").simplify(.03)
            if self.rooms:
                low = p.difference(s.union_all([r[0] for r in self.rooms])).buffer(-.01).buffer(.01, join_style="mitre").simplify(.03)
                self.prism(wall, low, DEEP, head, roof)
                self.prism(wall, p, head, high, roof)
            else:
                self.prism(wall, p, DEEP, high, roof)

    def extrude(self, f, name, shape, d0, d1, cap):
        """A long body with the outline of a gable, closed at the back."""
        f.relief(name, shape, d0, d1, "all", False)
        t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(shape))]
        v = f.map(np.array(t), d0)
        self.m.add(cap, v if f.flip else v[:, ::-1])

    def pane(self, shape, frame="sash", cols=1, rows=1, d=.03, b=.06, glass="glass", f=None):
        """A frame with its panes laid on it."""
        f = f or self.f
        f.relief(frame, shape, d, d, "none")
        x0, y0, x1, y1 = shape.bounds
        w, t = (x1 - x0 - b) / cols, (y1 - y0 - b) / rows
        for i in range(cols):
            for k in range(rows):
                p = s.box(x0 + b + i * w, y0 + b + k * t, x0 + (i + 1) * w, y0 + (k + 1) * t)
                if shape.geom_type == "Polygon" and len(shape.exterior.coords) > 5:
                    p = p.intersection(shape.buffer(-b, join_style="mitre"))
                f.relief(glass, p, d + .03, d + .03, "none")

    def deep(self, shapes, wall, frame="sash", cols=1, rows=1, d=-.18, sill=None, **kw):
        """Windows in holes of the wall."""
        for w in shapes:
            self.f.reveal(wall, w, d, 0)
            self.pane(w, frame, cols, rows, d, **kw)
            if sill:
                x0, y0, x1, _ = w.bounds
                self.f.box(sill, x0 - .08, x1 + .08, y0 - .12, y0, -.02, .09, (0, 4))

    def shop(self, shape, wall, frame, cols, d=-.15, b=.06, rail=None):
        """A large clear window with bars."""
        f = self.f
        x0, y0, x1, y1 = shape.bounds
        f.reveal(wall, shape, d, 0)
        f.relief("clear", shape, d, d, "none")
        for k in range(cols + 1):
            c = x0 + b / 2 + (x1 - x0 - b) * k / cols
            f.relief(frame, s.box(c - b / 2, y0, c + b / 2, y1).intersection(shape), d + .03, d + .03, "none")
        for h in [y0 + b / 2, y1 - b / 2] + ([rail] if rail else []):
            f.relief(frame, s.box(x0, h - b / 2, x1, h + b / 2), d + .035, d + .035, "none")

    def leaf(self, x0, x1, top, name, d=-.12, y0=.05):
        """A door standing in front of a shop window or in a hole, with its frame and handle."""
        f = self.f
        for a, b, p, q in ((x0, x0 + .08, y0, top), (x1 - .08, x1, y0, top), (x0, x1, top - .1, top), (x0, x1, y0, y0 + .3)):
            f.relief(name, s.box(a, p, b, q), d + .07, d + .07, "none")
        f.relief("stone", s.box(x1 - .22, .9, x1 - .18, 1.3), d + .1, d + .1, "none")

    def strip(self, name, s0, s1, h0, h1, d, back=0):
        """A raised upright strip: front and two sides only."""
        self.f.box(name, s0, s1, h0, h1, back, d, (0, 1, 4))

    def course(self, name, h0, h1, d, s0=0, s1=None):
        """A raised level band without ends."""
        self.f.box(name, s0, self.W if s1 is None else s1, h0, h1, 0, d, (3, 4, 5))

    def rails(self, name, s0, s1, h0, h1, d, pitch=.45, w=.03):
        f = self.f
        for h in (h0, h1 - .05):
            f.relief(name, s.box(s0, h, s1, h + .05), d, d, "none")
        n = max(2, round((s1 - s0) / pitch))
        for k in range(n + 1):
            c = s0 + w / 2 + (s1 - s0 - w) * k / n
            f.relief(name, s.box(c - w / 2, h0, c + w / 2, h1), d, d, "none")

    def bay(self, c, half, mid, out, y0, y1, wall, roof, foot=None, foot_h=1.0):
        """A canted bay. Gives its three faces as walls of their own."""
        f = self.f
        pts = [(c - half, 0), (c - mid, out), (c + mid, out), (c + half, 0)]
        e = lambda v: f.a + f.along * v[0] + f.out * v[1]
        self.m.prism(wall, [e(v) for v in [(c - half, -.05), *pts[1:3], (c + half, -.05)]], y0, y1, roof)
        if foot:
            low = [f.at(c - half * .55, y0 - foot_h, .0), f.at(c - mid * .5, y0 - foot_h, .05), f.at(c + mid * .5, y0 - foot_h, .05), f.at(c + half * .55, y0 - foot_h, .0)]
            top = [f.at(a, y0, d) for a, d in pts]
            for k in range(3):
                want = f.normal + np.array([0, -1, 0])
                self.quad(foot, [low[k], low[k + 1], top[k + 1], top[k]], want)
        return [self.front(p, q) for p, q in zip(pts, pts[1:])]
