"""Helpers for a house with one or more fronts, each read in the pixels of its own picture, or with several buildings in one outline. They
build on common.py. sample_corner.py shows how to use them."""
import letters
from common import *
from kit import Wall


_rail, _bump = Front.railing, Front.bump
Front.railing = lambda f, name, s0, s1, h0, h1, d, pitch=.14: _rail(f, name, s0, s1, h0, h1, d, pitch * 1.6)
Front.bump = lambda f, name, x, h, r, d, out=None, sides=3: _bump(f, name, x, h, r, d, out, sides)


class Block(House):
    keep = ()

    def sign(self, word, x0, x1, h0, h1, d, name="sash", thick=.15):
        if h1 - h0 < .18:
            print(f"NOT LEGIBLE: the letters of {word} are {h1 - h0:.2f} m high, and need 0.18 m. Make them higher, or leave them out")
        shape = letters.text(word, x0, x1, h0, h1, thick)
        self.f.relief(name, shape.simplify(.035), d + .015, d + .015, "none")

    def __init__(self, key, mats, views, H=None):
        """views: for each front (left, right, ground, top) in its picture. top is where the height H lies."""
        first = views[0]
        super().__init__(key, mats, (*first, H))
        o = self.j["origin"]
        c = self.plan.representative_point()
        self.mid = (c.x, c.y)
        self.H = H or self.j["fronts"][0]["height"]
        self.sides = []
        for fr, v in zip(self.j["fronts"], views):
            a, b = ((q[0] - o[0], q[1] - o[1]) for q in (fr["left"], fr["right"]))
            self.sides.append((Front(self.m, *inset(a, b, self.mid, IN), inside=self.mid), v))
        self.use(0)

    def use(self, i):
        self.f, (self.left, right, self.y0, top) = self.sides[i]
        self.W = self.f.length
        self.kx = self.W / (right - self.left)
        self.ky = self.H / (self.y0 - top)
        return self

    def strips(self, depth):
        out = []
        for f, _ in self.sides:
            q = lambda t, d: f.a + f.along * t + f.out * d
            out.append(s.Polygon([q(-.3, .6), q(f.length + .3, .6), q(f.length + .3, -depth), q(-.3, -depth)]))
        return s.union_all(out)

    def body(self, wall, head, roof="slate", inner="in", floor="slate", cap=99):
        """The walls behind the fronts, the roofs and the shop rooms."""
        H = self.H
        core = self.plan.difference(self.strips(.42))
        self.use(0)
        roofs = self.j["roofs"]
        for k, r in enumerate(roofs):
            band = self.slab(r["from_front"] if k else -1, r["to"] if r is not roofs[-1] else 60).intersection(core)
            h = H - .3 if k == 0 else min(r["height"], H + cap)
            self.prism(wall, band, head, h, roof)
        rooms = self.strips(2.6).intersection(self.plan.buffer(-.14, join_style="mitre")).difference(self.strips(.42))
        low = self.plan.difference(self.strips(.42).union(rooms.buffer(.01, join_style="mitre"))).buffer(-.002).buffer(.002, join_style="mitre")
        self.prism(wall, low, DEEP, head, roof)
        liner = rooms.difference(self.plan.buffer(-.17, join_style="mitre"))
        self.prism(inner, liner, .04, head)
        both = len(self.sides) > 1
        for i in range(len(self.sides)):
            self.use(i)
            f, W = self.f, self.W
            a, b = (1.0, W - 1.0) if both else (.14, W - .14)
            f.box(floor, .1, W - .1, DEEP, .04 - i * .004, -2.5, -.05, (0,))
            f.box(inner, a, b, .04, head, -2.48, -2.44, (0, 1, 3, 5))
            f.box(inner, a, b, head - .03 - i * .004, head - i * .004, -2.48, -.3, (1,))
        self.use(0)

    def parts(self, head, parts, inner="in", floor="slate"):
        """Like body(), for several buildings in one outline. parts has (left, right, height, wall, roof) of each, in metres along the first
        front. Then draw each with face(wall, head, height, holes, s0=left, s1=right)."""
        H, self.H = self.H, head
        self.body(parts[0][3], head, parts[0][4], inner, floor, 0)
        self.H = H
        f, core = self.sides[0][0], self.plan.difference(self.strips(.42))
        for left, right, high, wall, roof in parts:
            q = lambda t, d: f.a + f.along * t + f.out * d
            a, b = (-60 if left < .1 else left), (f.length + 60 if right > f.length - .1 else right)
            self.prism(wall, core.intersection(s.Polygon([q(a, 9), q(b, 9), q(b, -90), q(a, -90)])), head - .3, high - .3, roof)

    def face(self, name, h0, h1, holes, d=0, s0=0, s1=None):
        f = self.f
        r = s.box(s0, h0, self.W if s1 is None else s1, h1)
        f.relief(name, r.difference(s.union_all(holes)), d, d, "none")
        f.relief(name, r, d - .45, d, "all", False)

    def wins(self, xs, y0, y1):
        """Window shapes from pixel pairs across and one pair down."""
        return [self.rect(a, b, y0, y1) for a, b in xs]

    def glaze(self, shapes, wall, cols=2, rows=2, sill="stone", **kw):
        for w in shapes:
            self.win(w, wall, cols, rows, sill=sill, **kw)

    def shopwin(self, shape, wall, cols, frame="iron", rows=1):
        self.win(shape, wall, cols, rows, -.16, None, frame, False, "clear")

    def lintel(self, name, shape, h=.22, out=.05, wide=.1):
        x0, _, x1, y1 = shape.bounds
        self.f.box(name, x0 - wide, x1 + wide, y1, y1 + h, 0, out, (4,))

    def hood(self, name, shape):
        """A lintel with its own small cornice and two brackets."""
        x0, _, x1, y1 = shape.bounds
        f = self.f
        f.box(name, x0 - .1, x1 + .1, y1 + .06, y1 + .2, 0, .05, (4,))
        f.box(name, x0 - .18, x1 + .18, y1 + .2, y1 + .3, 0, .12, (4,))
        for c in (x0 - .06, x1 + .06):
            f.box(name, c - .05, c + .05, y1 - .16, y1 + .06, 0, .08, (4,))

    def band(self, name, py, h=.14, out=.08, s0=0, s1=None):
        y = self.Y(py)
        self.f.box(name, s0, self.W if s1 is None else s1, y - h / 2, y + h / 2, 0, out, (4,))

    def lamp(self, px, py, shade="iron"):
        f, c, h = self.f, self.X(px), self.Y(py)
        f.beam("iron", (c, h + .2), (c, h + .02), .03, .03, .1)
        f.lathe(shade, c, .1, [(.02, h + .08), (.11, h - .06), (.04, h - .08)], 6)

    def cafe(self, c, d, seat="wood"):
        """A small table and two chairs inside."""
        f = self.f
        f.box(seat, c - .28, c + .28, .72, .76, d - .28, d + .28, (0,))
        f.box("iron", c - .03, c + .03, .04, .72, d - .03, d + .03, (0, 1))
        for q in (-.48, .48):
            f.box(seat, c + q - .17, c + q + .17, .04, .48, d - .17, d + .17, (0, 3, 5))
            e = c + q * 1.33
            f.box(seat, e - .025, e + .025, .48, .95, d - .16, d + .16, (0, 2, 4))

    def lights(self, x0, x1, h, d=-1.2, n=4, name="lamp"):
        for k in range(n):
            c = x0 + (k + .5) * (x1 - x0) / n
            self.f.box(name, c - .09, c + .09, h, h + .1, d - .09, d + .09, (1, 2, 4))

    def counter(self, x0, x1, top="stone", front="wood", d=-1.9):
        f = self.f
        f.box(front, x0, x1, .04, 1.0, d, d + .45, (0,))
        f.box(top, x0 - .05, x1 + .05, 1.0, 1.07, d - .05, d + .5)
        n = max(1, int((x1 - x0) / .55))
        for k in range(n):
            a = x0 + k * (x1 - x0) / n
            f.box(top, a + .08, a + (x1 - x0) / n - .08, .18, .86, d + .45, d + .47, (0, 1, 3, 4, 5))

    def pots(self, x0, x1, h, n, d, leaf="green", pot="iron"):
        f = self.f
        for k in range(n):
            c = x0 + (k + .5) * (x1 - x0) / n
            f.box(pot, c - .13, c + .13, h, h + .22, d - .09, d + .07, (0, 3, 4, 5))
            f.bump(leaf, c, h + .3, .18, d - .02, .12, 4)

    def flat_windows(self, a, b, wall, rows, frac=.55):
        """Windows laid on a wall of the plan that has no photo of its own, such as a cut corner."""
        o = self.j["origin"]
        g = Front(self.m, (a[0] - o[0], a[1] - o[1]), (b[0] - o[0], b[1] - o[1]), inside=self.mid)
        L = g.length
        for h0, h1 in rows:
            w = s.box(L * (1 - frac) / 2, h0, L * (1 + frac) / 2, h1)
            g.relief("glass", w, .006, .006, "none")
            g.surround("sash", w, .07, 0, .03, False)
            g.box("sash", L / 2 - .02, L / 2 + .02, h0, h1, .006, .025, (4,))
            g.box("sash", L * (1 - frac) / 2, L * (1 + frac) / 2, (h0 + h1) / 2 - .03, (h0 + h1) / 2 + .03, .006, .025, (4,))
            g.box("stone", L * (1 - frac) / 2 - .12, L * (1 + frac) / 2 + .12, h0 - .12, h0 - .03, 0, .08, (4,))
        return g

    def save(self):
        """At most 12 materials: the least used colour goes to the nearest one."""
        m = self.m
        count = lambda n: sum(len(t) for t in m.tris[n])
        rgb = lambda n: np.array([m.materials[n][0] >> k & 255 for k in (16, 8, 0)])
        while len(used := [n for n in m.tris if count(n)]) > 12:
            least = min((n for n in used if n not in ("clear", "glass", "slate", *self.keep)), key=count)
            near = min((n for n in used if n not in ("clear", "glass", least)), key=lambda n: np.linalg.norm(rgb(n) - rgb(least)))
            print("merged", least, "into", near)
            m.tris[near] += m.tris[least]
            m.tris[least] = []
        super().save()

    def parapet(self, wall, H, cap="stone"):
        self.f.box(cap, 0, self.W, H, H + .07, -.55, .05)
