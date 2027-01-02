"""Helpers for the large houses, on top of block.py. Sizes are in metres, or in pixels of a picture through X() and Y()."""
from block import *

box_ = s.box


class Big(Block):
    def __init__(self, key, mats):
        self.key = key
        self.j = json.loads((HERE / f"{key}.json").read_text())
        self.m = Model(mats)
        o = self.j["origin"]
        self.pt = lambda q: (q[0] - o[0], q[1] - o[1])
        self.plan = s.Polygon([self.pt(q) for q in self.j["plan"]])
        c = self.plan.representative_point()
        self.mid = (c.x, c.y)
        self.fronts = [self.edge(fr["left"], fr["right"]) for fr in self.j["fronts"]]
        self.cuts, self.rooms, self.head = [], [], 3
        self.f0 = self.fronts[0]
        self.use(0)

    def edge(self, a, b):
        """The wall from a to b in grid coordinates, left to right as seen from outside."""
        a, b = np.array(self.pt(a)), np.array(self.pt(b))
        n = (b - a) / np.linalg.norm(b - a)
        inside = tuple((a + b) / 2 + np.array([-n[1], n[0]]))     # inside is on the left when one goes left to right
        return Front(self.m, *inset(a, b, inside, IN), inside=inside)

    def use(self, f, left=0, right=None, y0=0, ky=-1, base=0):
        self.f = self.fronts[f] if isinstance(f, int) else f
        self.W = self.f.length
        self.left, self.kx = left, self.W / (right - left) if right else 1
        self.Y = lambda p: base + (y0 - p) * ky
        return self.f

    def cut(self, f, high=.42, low=None):
        """How far the body stands behind a front, above and below head."""
        self.cuts.append((self.fronts[f] if isinstance(f, int) else f, high, low or high))

    def strip(self, k):
        out = []
        for c in self.cuts:
            f, d = c[0], c[k]
            q = lambda t, e: f.a + f.along * t + f.out * e
            out.append(s.Polygon([q(-.13, .6), q(f.length + .13, .6), q(f.length + .13, -d), q(-.13, -d)]))
        return s.union_all(out)

    def band_of(self, d0, d1, f=None, s0=-90, s1=90):
        """The part of the plan between two distances behind a front."""
        f = f or self.f0
        q = lambda t, d: f.a + f.along * t - f.out * (d - IN)
        return self.plan.intersection(s.Polygon([q(s0, d0), q(s1, d0), q(s1, d1), q(s0, d1)]))

    def walls(self, name, shape, y0, y1, top=None):
        # Shrink and grow, so that no hairline is left where two shapes were cut.
        for p in s.get_parts(shape.buffer(-.01, join_style="mitre").buffer(.01, join_style="mitre")):
            if p.geom_type != "Polygon" or p.area < .05:
                continue
            p = s.geometry.polygon.orient(p.simplify(.01))
            t = lambda q, y: (q[0], y, -q[1])
            for r in [p.exterior, *p.interiors]:
                c = list(r.coords)
                self.m.add(name, [x for a, b in zip(c, c[1:]) for x in ([t(a, y0), t(b, y0), t(b, y1)], [t(a, y0), t(b, y1), t(a, y1)])])
            if top:
                self.m.add(top, [[t(q, y1) for q in list(s.geometry.polygon.orient(x).exterior.coords)[:3]]
                                 for x in s.get_parts(s.constrained_delaunay_triangles(p))])

    def body(self, wall, parts, roof="slate"):
        """parts: (shape, height), then the wall and the height it starts at, if they differ. Call it after the rooms."""
        low = self.plan.difference(self.strip(2)).difference(s.union_all(self.rooms) if self.rooms else s.Polygon())
        self.walls(wall, low, DEEP, self.head)
        for shape, top, *w in parts:
            self.walls(w[0] if w else wall, shape.difference(self.strip(1)), w[1] if len(w) > 1 else self.head if top > self.head else DEEP, top, roof)

    def behind(self, name, shape, d):
        """A sheet that faces away from the street."""
        self.f.relief(name, shape, d, d, "none")
        self.m.tris[name][-1] = self.m.tris[name][-1][:, ::-1]

    def eaves(self, name, profile, s0, s1):
        self.f.sweep(name, profile, s0, s1, True)
        for k in (-1, -2):
            self.m.tris[name][k] = self.m.tris[name][k][:, ::-1]

    def face(self, name, h0, h1, holes=(), d=0, s0=0, s1=None, back=.45):
        r = box_(s0, h0, self.W if s1 is None else s1, h1)
        self.f.relief(name, r.difference(s.union_all(list(holes))) if len(holes) else r, d, d, "none")
        self.f.relief(name, r, d - back, d, "all", False)

    def quad(self, name, x0, x1, h0, h1, d):
        self.f.relief(name, box_(x0, h0, x1, h1), d, d, "none")

    def panes(self, w, frame="iron", cols=1, rows=1, d=-.15, t=.06, glass="glass"):
        """A frame with panes in front of it. rows is a number, or the shares of the height from the bottom."""
        x0, h0, x1, h1 = w if isinstance(w, tuple) else (w.bounds[0], w.bounds[1], w.bounds[2], w.bounds[3])
        self.quad(frame, x0, x1, h0, h1, d)
        at = [0, *rows, 1] if isinstance(rows, (list, tuple)) else np.linspace(0, 1, rows + 1)
        for a, b in zip(at, at[1:]):
            for k in range(cols):
                e = (x1 - x0) / cols
                self.quad(glass, x0 + k * e + t, x0 + (k + 1) * e - t, h0 + (h1 - h0) * a + t, h0 + (h1 - h0) * b - t, d + .02)

    def room(self, x0, x1, h0, h1, d=-.2, deep=2.2, inner="in", floor="floor", goods=0, names=("red", "sash", "wood"), shelves=(1.0, 1.6)):
        f = self.f
        q = lambda a, e: f.a + f.along * a + f.out * e
        self.rooms.append(s.Polygon([q(x0 - .05, 1), q(x1 + .05, 1), q(x1 + .05, d - deep - .05), q(x0 - .05, d - deep - .05)]))
        self.head = max(self.head, h1 + .02)
        c = [f.at(a, h, e) for h in (h0, h1) for a, e in ((x0, d), (x1, d), (x1, d - deep), (x0, d - deep))]
        for name, skip in ((floor, (1, 2, 3, 4, 5)), (inner, (0, 2))):
            self.m.hexa(name, c, skip)
            # Turn the faces inwards. hexa() orients them outwards.
            self.m.tris[name][-1] = self.m.tris[name][-1][:, ::-1]
        back = d - deep
        for k, h in enumerate(shelves if goods else ()):
            f.box("wood", x0 + .3, x1 - .3, h0 + h - .05, h0 + h, back + .02, back + .4, (0, 3, 4, 5))
            for i in range(goods):
                e = x0 + .3 + (i + .5) * (x1 - x0 - .6) / goods
                f.box(names[(i + k) % len(names)], e - .12, e + .12, h0 + h, h0 + h + .22 + .05 * ((i * 7 + k * 3) % 4), back + .1, back + .35, (0, 3, 4, 5))

    def shop(self, x0, x1, h0, h1, wall, frame="iron", cols=3, d=-.2, door=None, stall=.45, stallname=None, transom=None, **kw):
        """A shop window with a room behind it. door is (left, right) of a glazed door."""
        f = self.f
        w = box_(x0, h0, x1, h1)
        f.reveal(wall, w, d, 0 if kw.get("out") is None else kw.pop("out"))
        ring = w.difference(box_(x0 + .07, h0 + stall, x1 - .07, h1 - .07))
        bars = [box_(x0 + (x1 - x0) * k / cols - .03, h0 + stall, x0 + (x1 - x0) * k / cols + .03, h1) for k in range(1, cols)]
        if door:
            bars = [b for b in bars if b.bounds[2] < door[0] or b.bounds[0] > door[1]]
            ring = ring.difference(box_(door[0] + .1, h0 + .25, door[1] - .1, h0 + stall + .01))
            bars += [box_(door[0] - .04, h0, door[0] + .1, h1), box_(door[1] - .1, h0, door[1] + .04, h1), box_(door[0], h0 + 2.1, door[1], h0 + 2.2)]
            f.box("sash", door[1] - .08, door[1] - .03, h0 + .95, h0 + 1.25, d + .02, d + .07)
        if transom:
            bars.append(box_(x0, transom, x1, transom + .06))
        f.relief(frame, s.union_all([ring, *bars]).intersection(w).simplify(.005), d + .01, d + .01, "none")
        if stallname:
            for a, b in (((x0, door[0] - .04), (door[1] + .04, x1)) if door else ((x0, x1),)):
                if b - a > .1:
                    self.quad(stallname, a + .02, b - .02, h0, h0 + stall - .05, d + .03)
        self.quad("clear", x0, x1, h0, h1, d)
        self.room(x0 + .02, x1 - .02, h0, h1, d - .02, **kw)

    def ring(self, name, x, h, r, d, t=.08, q=2):
        p = s.Point(x, h).buffer(r, quad_segs=q)
        self.f.relief(name, p.difference(p.buffer(-t)), d, d, "none")


EXTRA = {"floor": (0x6d6660, 0, .8), "wood": (0x86603c, 0, .7), "red": (0x9c3d30, 0, .7)}
