"""Helpers for large houses with many fronts, such as theatres. Fronts are named, x is read in the pixels of a picture, heights are in metres."""
from block import *


_plain = Front.box


def lean(self, name, s0, s1, h0, h1, d0, d1, skip=()):
    """Trim on a wall: leave out the faces that nobody sees."""
    if d0 >= -.05 and (not skip or 4 in skip):
        skip = {4, *skip}
        if d1 - d0 <= .085:
            skip |= {0, 1, 3, 5}
        elif h1 - h0 < 1:
            skip |= {1} if h0 > 3 else {0} if h1 < 1.3 else set()
        if d1 - d0 < .16 and (s1 - s0 > 1.2 or s1 - s0 > .45 and h1 - h0 < .45) or s0 <= .01 and s1 >= self.length - .01:
            skip |= {3, 5}
        skip = tuple(skip)
    _plain(self, name, s0, s1, h0, h1, d0, d1, skip)


def railing(f, name, s0, s1, h0, h1, d, pitch=.3):
    for h in (h0 + .08, h1 - .1):
        f.relief(name, s.box(s0, h, s1, h + .05), d, d, "none")
    n = max(2, round((s1 - s0) / pitch))
    for k in range(n):
        c = s0 + (k + .5) * (s1 - s0) / n
        f.relief(name, s.box(c - .015, h0, c + .015, h1), d, d, "none")


_relief, _bumps = Front.relief, Front.bump


def relief(self, name, shape, d0, d1, sides="all", face=True):
    """A thin flat shape needs no edges."""
    if face and sides == "all" and d0 >= 0 and d1 - d0 <= .12:
        sides = "none"
    _relief(self, name, shape, d0, d1, sides, face)


def row(self, name, s0, s1, pitch, width, h0, h1, d0, d1):
    """Blocks below a cornice, seen from the street."""
    n = max(1, round((s1 - s0) / pitch))
    for k in range(n):
        c = s0 + (k + .5) * (s1 - s0) / n
        _plain(self, name, c - width / 2, c + width / 2, h0, h1, d0, d1, (1, 3, 4, 5))


Front.box, Front.railing, Front.relief, Front.row = lean, railing, relief, row
Front.bump = lambda f, name, x, h, r, d, out=None, sides=4: _bumps(f, name, x, h, r, d, out, min(sides, 4))


class Big(Block):
    def __init__(self, key, mats, lines):
        """lines: name -> (left point, right point, left px, right px). The points are keys of fronts or grid points."""
        self.key, self.j = key, json.loads((HERE / f"{key}.json").read_text())
        self.m = Model(mats)
        o = self.j["origin"]
        self.pt = lambda q: np.array([q[0] - o[0], q[1] - o[1]], float)
        self.plan = s.Polygon([self.pt(q) for q in self.j["plan"]])
        fr = {f["key"]: f for f in self.j["fronts"]}
        self.sides = {}
        for n, (a, b, l, r) in lines.items():
            a = fr[a]["left"] if isinstance(a, str) else a
            b = fr[b]["right"] if isinstance(b, str) else b
            a, b = self.pt(a), self.pt(b)
            mid = (a + b) / 2 + np.array([a[1] - b[1], b[0] - a[0]])
            self.sides[n] = (Front(self.m, *inset(a, b, mid, IN), inside=mid), l, r)

    def use(self, n):
        self.f, self.left, right = self.sides[n]
        self.W = self.f.length
        self.kx = self.W / (right - self.left)
        return self.f

    def R(self, x0, x1, h0, h1):
        return s.box(self.X(x0), h0, self.X(x1), h1)

    def zone(self, n, s0, s1, d0, d1):
        """A rectangle on the ground, d metres behind a front."""
        f = self.sides[n][0]
        q = lambda t, d: f.a + f.along * t - f.out * d
        return s.Polygon([q(s0, d0), q(s1, d0), q(s1, d1), q(s0, d1)])

    def strips(self, depth=.42):
        return s.union_all([self.zone(n, -.3, f.length + .3, -.6, depth) for n, (f, *_) in self.sides.items()])

    def mass(self, zones, rooms=()):
        """zones: (polygon or None for the rest, height, wall, roof). rooms: (front, s0, s1, head, wall, floor)."""
        rest = self.plan.difference(self.strips())
        front, done = self.strips(), []
        holes = [(self.zone(n, a, b, -1, 2.6), h) for n, a, b, h, *_ in rooms]
        for poly, h, wall, roof in zones:
            piece = rest if poly is None else rest.intersection(poly)
            rest = rest if poly is None else rest.difference(poly)
            for p in s.get_parts(piece.buffer(-.002).buffer(.002, join_style="mitre")):
                if p.geom_type == "Polygon" and p.area > .02:
                    for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(p.exterior))):
                        c = list(s.geometry.polygon.orient(t).exterior.coords)[:3]
                        self.m.add(roof, [[(q[0], h, -q[1]) for q in c]])
            cut = s.union_all([r for r, _ in holes]) if holes else s.Polygon()
            for p in s.get_parts(piece.buffer(-.002).buffer(.002, join_style="mitre")):
                if p.geom_type != "Polygon" or p.area < .02:
                    continue
                e = list(s.geometry.polygon.orient(p).exterior.coords)
                for a, b in zip(e, e[1:]):
                    edge = s.LineString([a, b])
                    for part in [*s.get_parts(edge.difference(cut)), *s.get_parts(edge.intersection(cut))]:
                        if part.geom_type != "LineString" or part.length < .01:
                            continue
                        a, b = np.array(part.coords[0]), np.array(part.coords[-1])
                        mid = part.interpolate(.5, True)
                        out = np.array(mid.coords[0]) + np.array([b[1] - a[1], a[0] - b[0]]) / part.length * .05
                        over = [q for r, q in holes if r.contains(mid)]
                        y = max(over) if over else DEEP       # above a room the wall begins at its ceiling
                        if h - y < .05 or front.contains(s.Point(out)) or any(z.contains(s.Point(out)) and top >= h for z, top in done):
                            continue        # behind a front or a higher part
                        v = lambda q, y: (q[0], y, -q[1])
                        self.m.add(wall, [[v(a, y), v(b, y), v(b, h)], [v(a, y), v(b, h), v(a, h)]])
            done.append((piece, h))
        for n, a, b, head, inner, floor, *g in rooms:
            f, g = self.sides[n][0], g[0] if g else 0
            f.box(floor, a, b, min(DEEP, g - .1), g + .04, -2.6, -.05, (0, 4))
            f.box(inner, a, b, g + .04, head, -2.58, -2.54, (0, 1, 3, 4, 5))
            f.box(inner, a, b, head - .03, head, -2.58, -.2, (1, 3, 4, 5))
            f.box(inner, a, a + .03, g + .04, head, -2.58, -.2, (0, 1, 2, 4, 5))
            f.box(inner, b - .03, b, g + .04, head, -2.58, -.2, (0, 1, 2, 3, 4))

    def cheeks(self, wall, shape, d):
        """The sides of an opening. The lower side of a square one lies under its sill."""
        f = self.f
        if len(shape.exterior.coords) != 5:
            return f.reveal(wall, shape, d, 0)
        x0, h0, x1, h1 = shape.bounds
        q = [f.at(a, b, c) for a, b in ((x0, h0), (x0, h1), (x1, h1), (x1, h0)) for c in (d, 0)]
        for i in (0, 2, 4):
            a, b, c, e = q[i], q[i + 1], q[i + 3], q[i + 2]
            t = np.array([[a, b, c], [a, c, e]])
            mid = f.at((x0 + x1) / 2, (h0 + h1) / 2, d / 2)
            f.m.add(wall, t if np.dot(np.cross(b - a, c - a), mid - (a + c) / 2) > 0 else t[:, ::-1])

    def pane(self, shape, wall, cols=2, rows=2, d=-.16, edge=.07, bar=.045, sash="sash", glass="glass", sill="stone", ends=False, split=None, flush=False):
        """A window of few triangles: a white leaf with panes of glass on it. split is the share of the height below the cross bar."""
        f, d = self.f, .03 if flush else max(d, -.38)
        x0, h0, x1, h1 = shape.bounds
        if flush:       # on a back wall: no hole and no depth
            pass
        else:
            self.cheeks(wall, shape, d)
        f.relief(sash, shape, d, d, "none")
        if cols > 1 and rows > 1:
            core = shape.buffer(-edge, join_style="mitre")
            f.relief(glass, core, d + .025, d + .025, "none")
            y = h0 + (h1 - h0) * split if split else None
            bars = [s.box(x0 + (x1 - x0) * k / cols - bar / 2, h0, x0 + (x1 - x0) * k / cols + bar / 2, h1) for k in range(1, cols)]
            bars += [s.box(x0, q - bar / 2, x1, q + bar / 2) for q in ([y] if y else [h0 + (h1 - h0) * k / rows for k in range(1, rows)])]
            for b in bars:
                f.relief(sash, b.intersection(core), d + .045, d + .045, "none")
            cols = 0
        xs = np.linspace(x0 + edge, x1 - edge, max(cols, 1) + 1)
        ys = np.linspace(h0 + edge, h1 - edge, rows + 1)
        if split:
            ys[1] = h0 + (h1 - h0) * split
        core = None if len(shape.exterior.coords) == 5 else shape.buffer(-edge, join_style="mitre")
        for i in range(cols):
            for k in range(rows):
                p = s.box(xs[i] + (bar / 2 if i else 0), ys[k] + (bar / 2 if k else 0), xs[i + 1] - (bar / 2 if i < cols - 1 else 0), ys[k + 1] - (bar / 2 if k < rows - 1 else 0))
                f.relief(glass, p if core is None else p.intersection(core), d + .025, d + .025, "none")
        if sill:
            f.box(sill, x0 - .07, x1 + .07, h0 - .11, h0, 0, .08, (0, 4) if ends else (0, 3, 4, 5))

    def leaves(self, shape, wall, leaf, n=2, d=-.25, glass="glass", low=.9, top=.25, knob="iron"):
        """A door of n leaves, each with a pane."""
        f, d = self.f, max(d, -.38)
        x0, h0, x1, h1 = shape.bounds
        self.cheeks(wall, shape, d)
        f.relief(leaf, shape, d, d, "none")
        w = (x1 - x0) / n
        for k in range(n):
            a = x0 + k * w
            if glass:
                f.relief(glass, s.box(a + .13, h0 + low, a + w - .13, h1 - top).intersection(shape), d + .025, d + .025, "none")
            if k:
                f.relief(knob, s.box(a - .012, h0, a + .012, h1 - .05).intersection(shape), d + .03, d + .03, "none")
        f.box("stone", x0, x1, h0 - .06, h0 + .02, d, .06, (0, 3, 4, 5))

    def arch(self, x0, x1, h0, h1, steps=5):
        a, b = self.X(x0), self.X(x1)
        return self.f.opening((a + b) / 2, (b - a) / 2, h0, h1, True, steps)

    def segment(self, a, b, h, rise, t, n=5):
        """A curved band of thickness t over an opening."""
        u = np.linspace(0, 1, n + 1)
        top = [(a + (b - a) * q, h + rise * (1 - (2 * q - 1) ** 2)) for q in u]
        return s.Polygon(top + [(x, y - t) for x, y in top[::-1]])

    def oculus(self, c, h, r, wall, ring=None, sides=10):
        shape = s.Polygon([(c + r * np.cos(t), h + r * np.sin(t)) for t in np.arange(sides) * 2 * np.pi / sides])
        if ring:
            self.f.relief(ring, shape.buffer(.16, join_style="mitre").difference(shape), .08, .08, "none")
        return shape

    def mansard(self, name, s0, s1, h0, h1, d0, d1, back, top=None):
        f = self.f
        f.m.hexa(name, [f.at(s0, h0, -d0), f.at(s1, h0, -d0), f.at(s1, h0, -back), f.at(s0, h0, -back),
                        f.at(s0, h1, -d1), f.at(s1, h1, -d1), f.at(s1, h1, -back), f.at(s0, h1, -back)], (0,))

    def dorm(self, name, a, b, h0, h1, d0, d1, rise=.6, roof="slate", cols=2, rows=2, flat=False):
        f, e = self.f, .22
        f.box(name, a, b, h0, h1, d0, d1, (0, 4))
        w = s.box(a + e, h0 + .15, b - e, h1 - .2)
        f.relief("sash", w, d1 + .02, d1 + .02, "none")
        for i in range(cols):
            p = (w.bounds[2] - w.bounds[0] - .1) / cols
            x = w.bounds[0] + .05 + i * p
            for k in range(rows):
                q = (w.bounds[3] - w.bounds[1] - .1) / rows
                y = w.bounds[1] + .05 + k * q
                f.relief("glass", s.box(x + .02, y + .02, x + p - .02, y + q - .02), d1 + .04, d1 + .04, "none")
        if flat:
            f.box(roof, a - .15, b + .15, h1, h1 + .14, d0, d1 + .2)
        else:
            f.gable(name, a - .12, b + .12, h1, rise, d0, d1 + .12)
            f.box(name, a - .12, b + .12, h1 - .1, h1, d1, d1 + .12, (4,))

    def ring(self, name, out, h0, h1, region, under=None, inner=.15, style="round"):
        """A canopy or cornice that follows the plan, out metres from it, within a region."""
        shape = self.plan.buffer(out, quad_segs=3, join_style=style).difference(self.plan.buffer(-inner, join_style="mitre")).intersection(region.buffer(.02))
        solid = self.plan.buffer(.01)
        for p in s.get_parts(shape):
            if p.geom_type != "Polygon" or p.area < .02:
                continue
            p = p.simplify(.03)
            e = list(s.geometry.polygon.orient(p).exterior.coords)
            for a, b in zip(e, e[1:]):
                if not solid.contains(s.Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)):
                    self.m.add(name, [[(a[0], h0, -a[1]), (b[0], h0, -b[1]), (b[0], h1, -b[1])], [(a[0], h0, -a[1]), (b[0], h1, -b[1]), (a[0], h1, -a[1])]])
            for t in s.get_parts(s.constrained_delaunay_triangles(p)):
                c = list(s.geometry.polygon.orient(t).exterior.coords)[:3]
                self.m.add(under or name, [[(q[0], h0, -q[1]) for q in c[::-1]]])
                self.m.add(name, [[(q[0], h1, -q[1]) for q in c]])

    def stack(self, f, word, c, h0, h1, d, name, wide=.5, thick=.17):
        """A word written downwards."""
        n, old = len(word), self.f
        self.f = f
        step = (h1 - h0) / n
        for k, ch in enumerate(word):
            top = h1 - k * step
            self.sign(ch, c - wide / 2, c + wide / 2, top - step * .86, top, d, name, thick)
        self.f = old

    def blade(self, name, at, h0, h1, d0, d1, words, t=.3):
        """A sign that stands out from the wall. words: (word, share across, colour, width). It is written on both sides."""
        f = self.f
        f.box(name, at - t / 2, at + t / 2, h0, h1, d0, d1)
        for k in (-1, 1):
            p = lambda d: f.a + f.along * (at + k * t / 2) + f.out * d
            a, b = (p(d0), p(d1)) if k < 0 else (p(d1), p(d0))
            g = Front(self.m, a, b, inside=f.a + f.along * at + f.out * (d0 + d1) / 2)
            for word, share, colour, wide in words:
                self.stack(g, word, g.length * share, h0 + .2, h1 - .2, .01, colour, wide)
        for h in (h0 + .5, h1 - .5):
            f.box("iron", at - .04, at + .04, h, h + .08, -.05, d0, (4,))

    def balusters(self, name, s0, s1, h0, h1, d, pitch=.35):
        f = self.f
        f.box(name, s0, s1, h0, h0 + .12, d - .1, d + .1, (0, 4))
        f.box(name, s0, s1, h1 - .13, h1, d - .12, d + .12, (4,))
        n = max(1, round((s1 - s0) / pitch))
        for k in range(n):
            c = s0 + (k + .5) * (s1 - s0) / n
            f.box(name, c - .07, c + .07, h0 + .12, h1 - .13, d - .06, d + .06, (0, 1, 3, 4, 5))

    def flue(self, name, n, s0, s1, d0, d1, h0, h1, pots=3):
        f = self.sides[n][0]
        f.box(name, s0, s1, h0, h1, -d1, -d0, (0,))
        for k in range(pots):
            f.lathe(name, s0 + (k + .5) * (s1 - s0) / pots, -(d0 + d1) / 2, [(.12, h1), (.09, h1 + .35)], 4)
