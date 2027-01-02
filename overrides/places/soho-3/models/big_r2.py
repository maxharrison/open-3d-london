"""Helpers for the large houses, in metres: heights count from the pavement of the front in use."""
from block import *

_at, _map = Front.at, Front.map
Front.up = 0


def _up(f, sh, d):
    v = _map(f, sh, d)
    v[..., 1] += f.up
    return v


Front.at = lambda f, t, h, d: _at(f, t, h + f.up, d)
Front.map = _up
R = s.box
_plain = Front.box


def _thrifty(f, name, s0, s1, h0, h1, d0, d1, skip=()):
    """Leave out faces of trim on the wall that nobody in the street sees."""
    if d0 >= -.05 and len(skip) < 4:
        skip = tuple(skip) + (4,) + ((1,) if h0 > 3 and h1 - h0 < 1.3 else ()) + ((3, 5) if d1 - d0 < .17 and h1 - h0 < .5 and s1 - s0 > .9 else ())
        skip += (0,) if h1 - h0 > 2 and h0 < .1 else ()
        if d1 - d0 < .17 and h0 > 3.3:                  # thin plates keep the face, and one pair of edges where it shows
            skip += (1, 3, 5) if s1 - s0 > h1 - h0 else ((0, 1) if h0 < 6 else (0, 1, 3, 5))
    _plain(f, name, s0, s1, h0, h1, d0, d1, skip)


Front.box = _thrifty


class Big(Block):
    def __init__(self, key, mats, H, shown, level=True):
        n = len(json.loads((HERE / f"{key}.json").read_text())["fronts"])
        super().__init__(key, BASE | mats, [(0, 1, 0, -1)] * n, H)
        fr = self.j["fronts"]
        if level:
            for i in shown:
                self.sides[i][0].up = fr[i]["pavement"] - fr[0]["pavement"]
        self.shown, self.cuts, self.low = shown, [], []

    def use(self, i):
        self.f = self.sides[i][0]
        self.W = self.f.length
        return self

    def extra(self, a, b, up=0):
        """Draw on another wall of the plan."""
        o = self.j["origin"]
        self.f = Front(self.m, (a[0] - o[0], a[1] - o[1]), (b[0] - o[0], b[1] - o[1]), inside=self.mid)
        self.f.up, self.W = up, self.f.length
        return self.f

    def zone(self, i, x0, x1, d0, d1):
        f = self.sides[i][0]
        q = lambda t, d: f.a + f.along * t + f.out * d
        return s.Polygon([q(x0, d0), q(x1, d0), q(x1, d1), q(x0, d1)])

    def near(self, i, depth):
        return self.zone(i, -99, 199, 9, -depth)

    def room(self, x0, x1, top, deep=2.6, wall="in", floor="slate", ceil=None):
        """Call before mass(). A lit room behind an opening of the front in use."""
        f = self.f
        i = [k for k, v in enumerate(self.sides) if v[0] is f][0]
        self.low.append(self.zone(i, x0 - .06, x1 + .06, 1, -deep - .06))
        f.box(wall, x0, x1, 0, top, -deep - .05, -deep, (0, 1, 3, 4, 5))
        f.box(floor, x0, x1, -.05, .03, -deep, 0, (0, 2, 3, 4, 5))
        f.box(ceil or wall, x0, x1, top, top + .05, -deep, -.05, (1, 2, 3, 4, 5))
        f.box(wall, x0 - .05, x0, 0, top, -deep, -.05, (0, 1, 2, 4, 5))
        f.box(wall, x1, x1 + .05, 0, top, -deep, -.05, (0, 1, 2, 3, 4))

    def mass(self, head, zones, wall):
        """zones: (shape or None for the rest, height, wall, roof), the first that holds a place wins."""
        thin = [self.zone(i, -.3, self.sides[i][0].length + .3, .6, -.42) for i in self.shown]
        core = self.plan.difference(s.union_all(thin))
        foot = core.difference(s.union_all(self.low)) if self.low else core
        for p in s.get_parts(foot):                     # no roof, because the storeys above cover it
            if p.geom_type == "Polygon" and p.area > .05:
                c = np.asarray(s.geometry.polygon.orient(p).exterior.coords)
                at = lambda q, y: (q[0], y, -q[1])
                self.m.add(wall, [t for a, b in zip(c, c[1:]) for t in ([at(a, DEEP - 1.2), at(b, DEEP - 1.2), at(b, head)], [at(a, DEEP - 1.2), at(b, head), at(a, head)])])
        left = core.difference(s.union_all(self.cuts)) if self.cuts else core
        for shape, high, w, roof in zones:
            part = left if shape is None else left.intersection(shape)
            self.prism(w, part.buffer(-.001, join_style="mitre"), head, high, roof)
            if shape is not None:
                left = left.difference(shape)

    def pane(self, w, wall, cols=2, rows=2, d=-.2, bar="sash", sill=None, glass="glass", t=.045, rim=False):
        f = self.f
        x0, h0, x1, h1 = w.bounds
        if wall:
            if h0 > 3 and len(w.exterior.coords) == 5:       # the two sides and the head of the opening
                a = [(x0, h0), (x0, h1), (x1, h1), (x1, h0)]
                v = np.array([[f.at(*p, 0), f.at(*q, 0), f.at(*q, d), f.at(*p, d)] for p, q in zip(a, a[1:])])
                mid = f.at((x0 + x1) / 2, (h0 + h1) / 2, d / 2)
                for q in v:
                    good = np.dot(np.cross(q[1] - q[0], q[2] - q[0]), mid - q.mean(0)) > 0
                    q = q if good else q[::-1]
                    f.m.add(wall, [q[:3], q[[0, 2, 3]]])
            else:
                f.reveal(wall, w, d, 0)
        f.relief(glass, w, d, d, "none")
        if rim:
            f.relief(bar, w.difference(w.buffer(-.07, join_style="mitre")), d, d + .02, "none")
        for k in range(1, cols):
            c = x0 + (x1 - x0) * k / cols
            f.relief(bar, R(c - t / 2, h0, c + t / 2, h1).intersection(w), d, d + .025, "none")
        for k in range(1, rows):
            c = h0 + (h1 - h0) * k / rows
            f.relief(bar, R(x0, c - t / 2, x1, c + t / 2).intersection(w), d, d + .025, "none")
        if sill:
            f.box(sill, x0 - .08, x1 + .08, h0 - .1, h0, -.05, .09, (0, 4))

    def flat(self, name, x0, x1, h0, h1, d):
        self.f.relief(name, R(x0, h0, x1, h1), d, d, "none")

    def rail(self, name, x0, x1, h, d, pitch=.5, high=1.0):
        self.flat(name, x0, x1, h + high - .07, h + high, d)
        self.flat(name, x0, x1, h + .06, h + .11, d)
        n = round((x1 - x0) / pitch)
        for k in range(n):
            c = x0 + (k + .5) * (x1 - x0) / n
            self.flat(name, c - .025, c + .025, h, h + high, d)

    def poly(self, name, pts, h0, h1, top=None):
        """Upright prism from (along, out) points, such as a canted bay."""
        f = self.f
        g = s.Polygon([f.a + f.along * t + f.out * d for t, d in pts])
        self.m.prism(name, s.geometry.polygon.orient(g).exterior.coords[:-1], h0 + f.up, h1 + f.up, top)

    def bay(self, x0, x1, out, c, h0, h1, name):
        self.poly(name, [(x0, 0), (x0 + c, out), (x1 - c, out), (x1, 0)], h0, h1)

    def bayglass(self, x0, x1, out, c, h0, h1, bar="sash", mid=2):
        """Glass round a canted bay, with posts at its corners."""
        f = self.f
        self.bay(x0 + .05, x1 - .05, out - .06, c, h0, h1, "glass")
        for t, d in ((x0 + c, out - .05), (x1 - c, out - .05)):
            f.box(bar, t - .05, t + .05, h0, h1, d - .05, d + .05, (0, 1, 4))
        for k in range(1, mid):
            t = x0 + c + (x1 - x0 - 2 * c) * k / mid
            self.flat(bar, t - .03, t + .03, h0, h1, out - .035)
        self.flat(bar, x0 + c, x1 - c, h0 + (h1 - h0) * .62, h0 + (h1 - h0) * .62 + .06, out - .03)

    def word(self, text, c, h, high, d, name, width=None, thick=.17):
        """Letters in the middle of c, h metres up at their foot."""
        w = width or len(text) * high * .78
        self.sign(text, c - w / 2, c + w / 2, h, h + high, d, name, thick)
