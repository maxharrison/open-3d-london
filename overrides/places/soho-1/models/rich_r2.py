"""Helpers for the large fronts of Shaftesbury Avenue: cheap windows, bays, turrets, shops in zones and steep roofs. Builds on block.py."""
from block import *


_cut = Front.box


def box(self, name, s0, s1, h0, h1, d0, d1, skip=()):
    """Thin trim above the street needs no top."""
    if 4 in skip and h0 > 3 and h1 - h0 < .45 and -.05 <= d0 and d1 < .3:
        skip = tuple({*skip, 1})
    _cut(self, name, s0, s1, h0, h1, d0, d1, skip)


Front.box = box


def cornice(self, name, s0, s1, h0, h1, depth, d0=0, ends=True):
    """A cornice of few steps."""
    t = h1 - h0
    self.sweep(name, [(d0 + a * depth, h0 + b * t) for a, b in ((0, 0), (.4, .4), (.4, .55), (1, .7), (1, 1), (0, 1))], s0, s1, ends)


Front.cornice = cornice


def seg(x0, x1, h0, h1, rise, n=3):
    """An opening with a flat arch."""
    t = np.linspace(1, -1, n + 1)
    c, r = (x0 + x1) / 2, (x1 - x0) / 2
    return s.Polygon([(x0, h0), (x1, h0), *((c + r * q, h1 - rise * q * q) for q in t)])


class Rich(Block):
    slim = False        # cheaper shop windows and doors, for houses with many of them

    def __init__(self, key, mats, views, H=None, extra=(), alias=None):
        """extra: walls of the plan without a picture that lies flat, as (left, right) points. Their X is in metres."""
        super().__init__(key, BASE | mats, views, H)
        self.plan = self.plan.simplify(.12)
        self.alias = alias or {}
        o = self.j["origin"]
        for a, b in extra:
            a, b = ((q[0] - o[0], q[1] - o[1]) for q in (a, b))
            f = Front(self.m, *inset(a, b, self.mid, IN), inside=self.mid)
            self.sides.append((f, (0, f.length, views[0][2], views[0][3])))
        self.use(0)

    def save(self):
        """alias: names that take the colour of another material, to stay within twelve."""
        for a, b in self.alias.items():
            self.m.tris[b] += self.m.tris[a]
            self.m.tris[a] = []
        super().save()

    def sign(self, word, x0, x1, h0, h1, d, name="sash", thick=.15):
        high = h1 - h0
        if high < .18:
            print(f"NOT LEGIBLE: {word}")
        shape = letters.text(word, x0, x1, h0, h1, thick)
        self.f.relief(name, shape.simplify(.014 if high < .3 else min(.055 if self.slim else .035, .1 * high)), d + .015, d + .015, "none")

    def prism(self, name, shape, y0, y1, top=None):
        """A slim house has no lining on the side walls of its shops, only what back() draws."""
        if not (self.slim and y0 == .04):
            super().prism(name, shape, y0, y1, top)

    def back(self, head, inner, right=True):
        """The back wall and the side wall of the shops at the two ends of the front."""
        f, W = self.f, self.W
        for a, b, q, v in ((.15, 1.0, .16, 1), (W - 1.0, W - .15, W - .16, -1))[:2 if right else 1]:
            f.relief(inner, s.box(a, .04, b, head), -2.44, -2.44, "none")
            self.tri(inner, [f.at(q, .04, -2.44), f.at(q, head, -2.44), f.at(q, head, -.2), f.at(q, .04, -.2)], f.at(v, 0, 0) - f.at(0, 0, 0))

    def column(self, x0, x1, rows, wall, d=-.28, cols=2, high=2):
        """The inside of a tall slot in the wall with a window on each floor and plain wall between them."""
        f = self.f
        lo, hi = rows[0][0], rows[-1][1]
        f.relief("sash", s.box(x0, lo, x1, hi), d, d, "none")
        for q, v in ((x0, 1), (x1, -1)):
            self.tri(wall, [f.at(q, lo, d), f.at(q, hi, d), f.at(q, hi, 0), f.at(q, lo, 0)], f.at(v, 0, 0) - f.at(0, 0, 0))
        for k, (a, b) in enumerate(rows):
            self.tri(wall, [f.at(x0, b, d), f.at(x1, b, d), f.at(x1, b, 0), f.at(x0, b, 0)], (0, -1, 0))
            self.panes(f, "glass", s.box(x0, a, x1, b), cols, high, d + .025)
            if k:
                f.relief(wall, s.box(x0, rows[k - 1][1], x1, a), 0, 0, "none")
        return s.box(x0, lo, x1, hi)

    def pane(self, shape, wall, cols, frame):
        """A shop window without a frame, but with bars."""
        f = self.f
        x0, h0, x1, h1 = shape.bounds
        for a, b, c, e, v in ((x0, h0, x0, h1, (1, 0)), (x1, h0, x1, h1, (-1, 0))):
            self.tri(wall, [f.at(a, b, -.16), f.at(c, e, -.16), f.at(c, e, 0), f.at(a, b, 0)], f.at(*v, 0) - f.at(0, 0, 0))
        f.relief("clear", shape, -.16, -.16, "none")
        for k in range(1, cols):
            c = x0 + (x1 - x0) * k / cols
            f.relief(frame, s.box(c - .03, h0, c + .03, h1), -.13, -.13, "none")

    def lip(self, name, s0, s1, h0, h1, d1):
        """A long band: its front and its lower side."""
        self.f.box(name, s0, s1, h0, h1, 0, d1, (1, 3, 4, 5))

    def slab(self, d0, d1):
        f = self.f
        far = lambda q, d: f.a + f.along * q - f.out * (d - IN)
        return self.plan.intersection(s.Polygon([far(-60, d0), far(90, d0), far(90, d1), far(-60, d1)]))

    def P(self, q, d):
        return self.f.a + self.f.along * q + self.f.out * d

    def tri(self, name, pts, want):
        """A flat polygon of 3 or 4 points that faces want."""
        p = [np.asarray(q, float) for q in pts]
        t = [[p[0], p[k], p[k + 1]] for k in range(1, len(p) - 1)]
        t = [q if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), want) >= 0 else q[::-1] for q in t]
        self.m.add(name, [q for q in t if np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) > 1e-7])

    def panes(self, f, glass, shape, cols, rows, d, edge=.06, bar=.05, frame="sash"):
        """Panes before the plate of the frame, or one pane with bars when that is cheaper."""
        x0, h0, x1, h1 = shape.bounds
        plain = len(shape.exterior.coords) == 5
        x0, h0, x1, h1 = x0 + edge, h0 + edge, x1 - edge, h1 - edge
        if cols * rows > 3 or not plain:
            core = shape.buffer(-edge, join_style="mitre")
            f.relief(glass, core if plain else core.simplify(.02), d, d, "none")
            for k in range(1, cols):
                c = x0 + (x1 - x0) * k / cols
                f.relief(frame, s.box(c - bar / 2, h0, c + bar / 2, h1 - (0 if plain else .1)), d + .02, d + .02, "none")
            for k in range(1, rows):
                c = h0 + (h1 - h0) * k / rows
                f.relief(frame, s.box(x0, c - bar / 2, x1, c + bar / 2), d + .02, d + .02, "none")
            return
        core = None if plain else shape.buffer(-edge, join_style="mitre")
        for i in range(cols):
            for k in range(rows):
                a, b = x0 + (x1 - x0 + bar) * i / cols, x0 + (x1 - x0 + bar) * (i + 1) / cols - bar
                c, e = h0 + (h1 - h0 + bar) * k / rows, h0 + (h1 - h0 + bar) * (k + 1) / rows - bar
                q = s.box(a, c, b, e)
                f.relief(glass, q if plain else q.intersection(core).simplify(.02), d, d, "none")

    def flat(self, f, shape, cols=1, rows=2, d=.012, frame="sash", glass="glass"):
        """A window laid on a wall without an opening."""
        if frame:
            f.relief(frame, shape, d, d, "none")
        self.panes(f, glass, shape, cols, rows, d + .025, frame=frame)

    def w(self, shape, wall, cols=2, rows=2, d=-.16, out=0, sill=None, frame="sash", glass="glass"):
        f = self.f
        x0, h0, x1, h1 = shape.bounds
        if len(shape.exterior.coords) == 5:
            for (a, b), (c, e), want in (((x0, h0), (x0, h1), (1, 0)), ((x1, h0), (x1, h1), (-1, 0)), ((x0, h1), (x1, h1), (0, -1))):
                v = f.at(want[0], want[1], 0) - f.at(0, 0, 0)
                self.tri(wall, [f.at(a, b, d), f.at(c, e, d), f.at(c, e, out), f.at(a, b, out)], v)
        else:
            f.reveal(wall, shape, d, out)
        f.relief(frame, shape, d, d, "none")
        self.panes(f, glass, shape, cols, rows, d + .025, frame=frame)
        if sill:
            f.box(sill, x0 - .08, x1 + .08, h0 - .1, h0, -.05, out + .08, (0, 3, 4, 5))

    def ws(self, shapes, *a, **k):
        for q in shapes:
            self.w(q, *a, **k)

    def bar(self, name, s0, s1, h0, h1, d1, d0=0):
        """Trim: front, top, bottom and ends."""
        self.f.box(name, s0, s1, h0, h1, d0, d1, (3, 4, 5) if s0 <= .01 and s1 >= self.W - .01 else (4,))

    def post(self, name, s0, s1, h0, h1, d1, cap=None):
        """A flat pilaster, with a small capital if cap names its material."""
        self.f.box(name, s0, s1, h0, h1, 0, d1, (0, 1, 4))
        if cap:
            self.f.box(cap, s0 - .06, s1 + .06, h1 - .25, h1, d1 - .02, d1 + .08, (4,))

    def rail(self, x0, x1, h0, h1, d, pitch=.2, name="iron"):
        f = self.f
        for h in (h0, h1 - .05):
            f.box(name, x0, x1, h, h + .05, d - .04, d, (3, 5))
        n = max(2, round((x1 - x0) / pitch))
        for k in range(n + 1):
            c = x0 + .02 + (x1 - x0 - .04) * k / n
            f.relief(name, s.box(c - .014, h0, c + .014, h1), d, d, "none")

    def scallop(self, name, x0, x1, h0, rise, d0, d1, arc=False):
        self.f.gable(name, x0, x1, h0, rise, d0, d1, arc)

    def bay(self, name, x0, x1, out, cant, h0, h1, rows=(), cols=2, high=2, side=True, top=None, frame="sash", m=.16, glass="glass"):
        """A bay with slanted sides and windows laid on it. rows lists (low, high) of each floor."""
        pts = [self.P(x0, 0), self.P(x0 + cant, out), self.P(x1 - cant, out), self.P(x1, 0)]
        mid = self.P((x0 + x1) / 2, -3)
        for k in range(3):
            g = Front(self.m, pts[k], pts[k + 1], inside=mid)
            g.relief(name, s.box(0, h0, g.length, h1), 0, 0, "none")
            for a, b in rows:
                if k == 1 or side:
                    e = m if k == 1 else min(m * .7, g.length * .2)
                    self.flat(g, s.box(e, a, g.length - e, b), cols if k == 1 else 1, high if k == 1 or not self.slim else 1, frame=frame if k == 1 or high > 1 else None, glass=glass)
        for h, v in ((h0, -1), (h1, 1)):
            self.tri(top or name, [(p[0], h, -p[1]) for p in pts], (0, v, 0))

    def ring(self, name, x0, x1, out, cant, h0, h1, e, thin=False):
        """A moulding round a bay. A thin one has no top or bottom."""
        pts = [self.P(x0 - e, 0), self.P(x0 + cant - e * .5, out + e), self.P(x1 - cant + e * .5, out + e), self.P(x1 + e, 0)]
        mid = self.P((x0 + x1) / 2, -3)
        for k in range(3):
            g = Front(self.m, pts[k], pts[k + 1], inside=mid)
            g.relief(name, s.box(0, h0, g.length, h1), 0, 0, "none")
        if not thin:
            for h, v in ((h0, -1), (h1, 1)):
                self.tri(name, [(p[0], h, -p[1]) for p in pts], (0, v, 0))

    def corner(self, i, j, t):
        """The point t metres behind the fronts i and j, and the angle that looks out of the corner."""
        f, g = self.sides[i][0], self.sides[j][0]
        p, q = f.a - f.out * t, g.a - g.out * t
        k = np.linalg.solve(np.array([f.along, -g.along]).T, q - p)
        u = f.out + g.out
        return p + f.along * k[0], np.arctan2(u[1], u[0])

    def poly(self, c, phi, r, n=8):
        return [c + r * np.array([np.cos(a), np.sin(a)]) for a in phi + (np.arange(n) + .5) * 2 * np.pi / n]

    def loft(self, name, c, phi, rings, n=8):
        """A turned shape with n sides. rings lists (radius, height) from the bottom."""
        for (r0, h0), (r1, h1) in zip(rings, rings[1:]):
            A, B = self.poly(c, phi, r0, n), self.poly(c, phi, r1, n)
            for k in range(n):
                a, b, p, q = A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]
                o = (A[k] + A[(k + 1) % n]) / 2 - c if r0 > r1 else (B[k] + B[(k + 1) % n]) / 2 - c
                o = o / np.linalg.norm(o)
                self.tri(name, [(a[0], h0, -a[1]), (b[0], h0, -b[1]), (p[0], h1, -p[1]), (q[0], h1, -q[1])],
                         (o[0] * (h1 - h0), r0 - r1, -o[1] * (h1 - h0)))

    def turret(self, name, c, phi, r, h0, h1, rows, faces, frame="sash", m=.16, high=2):
        """Eight sides, of which the five outer ones are drawn. faces: those with a window, 0 looks out of the corner."""
        v = self.poly(c, phi, r)
        for i in range(-2, 3):
            g = Front(self.m, v[(i - 1) % 8], v[i % 8], inside=c)
            g.relief(name, s.box(0, h0, g.length, h1), 0, 0, "none")
            if i in faces:
                for a, b in rows:
                    self.flat(g, s.box(m, a, g.length - m, b), 1, high, frame=frame)

    def disc(self, name, c, phi, r, h0, h1):
        self.m.prism(name, self.poly(c, phi, r), h0, h1)

    def mansard(self, h1, run=1.0, d=.5, hips=None, name="slate", h0=None):
        """A steep roof behind the parapet: a slope behind each front and a flat top."""
        h0 = self.H - .32 if h0 is None else h0
        self.prism(name, self.plan.difference(self.strips(d + run)), h0, h1, name)
        keep = self.f
        for i, (f, _) in enumerate(self.sides):
            L = f.length
            a, b = hips[i] if hips else (0, 0)
            e = d + run
            lo = [f.at(0 + a * .35, h0, -d), f.at(L - b * .35, h0, -d)]
            up = [f.at(a, h1, -e), f.at(L - b, h1, -e)]
            self.tri(name, [lo[0], lo[1], up[1], up[0]], f.normal)
            for q, sg, t in ((0, -1, a), (L, 1, b)):
                if not t:
                    self.tri(name, [f.at(q, h0, -d), f.at(q, h0, -e), f.at(q, h1, -e)], f.at(sg, 0, 0) - f.at(0, 0, 0))
        self.f = keep

    def taper(self, name, x0, x1, h0, h1, d0, d1, t):
        f = self.f
        f.m.hexa(name, [f.at(x0, h0, d1), f.at(x1, h0, d1), f.at(x1, h0, d0), f.at(x0, h0, d0),
                        f.at(x0 + t, h1, d1 - t), f.at(x1 - t, h1, d1 - t), f.at(x1 - t, h1, d0), f.at(x0 + t, h1, d0)], (4,))

    def dorm(self, x0, x1, h0, h1, mat, cols=2, d1=-.1, d0=-2.0, head="flat", rise=.9, roof="slate", m=.2, over=.15, rows=2, low=.15):
        f = self.f
        f.box(mat, x0, x1, h0, h1, d0, d1, (0, 1, 4))
        g = s.box(x0 + m, h0 + low, x1 - m, h1 - m * .7)
        f.relief("sash", g, d1 + .012, d1 + .012, "none")
        self.panes(f, "glass", g, cols, rows, d1 + .037)
        if head == "none":
            self.tri(roof, [f.at(x0 - .05, h1, d1 + .1), f.at(x1 + .05, h1, d1 + .1), f.at(x1 + .05, h1, d0), f.at(x0 - .05, h1, d0)], (0, 1, 0))
        elif head == "flat":
            f.box(roof, x0 - over, x1 + over, h1, h1 + .14, d0, d1 + over, (4,))
        elif head == "hip":
            self.taper(roof, x0 - over, x1 + over, h1, h1 + rise, d0, d1 + over, .25)
        else:
            f.gable(mat, x0 - over, x1 + over, h1, rise, d0, d1 + over, head == "arc")
            if not self.slim:
                f.box(mat, x0 - over, x1 + over, h1 - .12, h1, d0, d1 + over, (1, 4))

    def leaf(self, shape, wall, leaf, glazed=False, light=0, d=-.2, frame="iron"):
        """A door of few triangles."""
        f = self.f
        x0, h0, x1, h1 = shape.bounds
        for a, b, c, e, v in ((x0, h0, x0, h1, (1, 0)), (x1, h0, x1, h1, (-1, 0)), (x0, h1, x1, h1, (0, -1))):
            self.tri(wall, [f.at(a, b, d), f.at(c, e, d), f.at(c, e, 0), f.at(a, b, 0)], f.at(*v, 0) - f.at(0, 0, 0))
        top = h1 - light
        if light:
            f.relief(frame, s.box(x0, top, x1, h1), d, d, "none")
            f.relief("glass", s.box(x0 + .07, top + .06, x1 - .07, h1 - .07), d + .02, d + .02, "none")
        body = s.box(x0, h0, x1, top)
        if glazed:
            pane = s.box(x0 + .1, h0 + .2, x1 - .1, top - .1)
            f.relief(leaf, body.difference(pane), d, d, "none")
            f.relief("clear", pane, d, d, "none")
        else:
            f.relief(leaf, body, d, d, "none")
            c = (x0 + x1) / 2
            for a, b in ((x0 + .12, x1 - .12),) if self.slim else ((x0 + .1, c - .05), (c + .05, x1 - .1)):
                for p, q in ((.2, .85), (1.0, top - h0 - .15)):
                    f.box(leaf, a, b, h0 + p, h0 + q, d, d + .035, (4,))
        if self.slim:
            return
        f.box("stone", x1 - .2, x1 - .15, h0 + .95, h0 + 1.15, d, d + .07, (4,))

    def zone(self, z0, z1, mat, top, wins=(), doors=(), wt=3.0, stall=.45, board=None, word=None, ink="sash", lh=.3, cols=2, frame="iron",
             riser=None, bx=None, bd=.1, wx=None):
        """The ground floor of one shop in its own colour. wins are (left, right), doors are (left, right, leaf, glazed, light)."""
        f = self.f
        W = [s.box(a, stall, b, wt) for a, b in wins]
        D = [s.box(a, .04, b, wt) for a, b, *_ in doors]
        f.relief(mat, s.box(z0, DEEP, z1, top).difference(s.union_all(W + D)), 0, 0, "none")
        for q in W:
            (self.pane if self.slim else self.shopwin)(q, mat, max(1, round((q.bounds[2] - q.bounds[0]) / 1.5)) if cols is None else cols, frame)
            if riser:
                f.box(riser, q.bounds[0], q.bounds[2], .05, stall - .03, 0, .04, (0, 4))
        for q, (_, _, leaf, glazed, light) in zip(D, doors):
            self.leaf(q, mat, leaf, glazed, light, frame=frame)
        if board:
            h0, h1, name = board
            a, b = bx or (z0 + .05, z1 - .05)
            if self.slim:
                bd = .03
                f.relief(name, s.box(a, h0, b, h1), bd, bd, "none")
            else:
                f.box(name, a, b, h0, h1, 0, bd, (4,))
            if word:
                lines = word.split("|")
                step = (h1 - h0) / len(lines)
                for k, q in enumerate(lines):
                    c = h1 - (k + .5) * step
                    u, v = wx or (a + .08, b - .08)
                    self.sign(q, u, v, c - lh / 2, c + lh / 2, bd + .005, ink, .18)

    def ends(self, mat, top):
        """The ends of the ground floor wall."""
        self.f.relief(mat, s.box(0, DEEP, self.W, top), -.45, 0, "all", False)

    def stacks(self, H, names=("brick", "stone")):
        """Chimneys that stand on the roof at height H."""
        f, W = self.sides[0][0], self.sides[0][0].length
        for c in self.j["chimneys"]:
            a, b = (.05, .6) if c["side"] == "left" else (W - .6, W - .05)
            d0 = c["from_front"]
            d1 = max(c["to"], d0 + .9)
            f.box(names[0], a, b, H - .4, c["top"] - .35, -d1, -d0, (0,))
            f.box(names[1], a - .03, b + .03, c["top"] - .35, c["top"] - .25, -d1 - .04, -d0 + .04)
            for k in range(0 if self.slim else 2):
                f.lathe(names[0], (a + b) / 2, -d0 - (k + .5) * (d1 - d0) / 2, [(.11, c["top"] - .25), (.09, c["top"] + .1)], 4)

    def twin(self, tris, one, piers, rows, strings, head, drains=(), B="brick", C="stone"):
        """The upper floors that 70 and 181 share: two groups of three lights and one single window, in stone frames."""
        f, H = self.f, self.H
        holes = [s.box(a, lo - .12, b, hi + .2) for a, b, _ in tris for lo, hi in rows] + [s.box(one[0], lo - .12, one[1], hi + .2) for lo, hi in rows]
        self.face(B, head, H, holes)
        for a, b, lights in [*tris, (one[0], one[1], [one[2]])]:
            for lo, hi in rows:
                q = [s.box(u, lo, v, hi) for u, v in lights]
                f.relief(C, s.box(a, lo - .12, b, hi + .2).difference(s.union_all(q)), -.02, .09)
                self.ws(q, C, 1, 2, out=.09)
            for k, (lo, hi) in enumerate(zip([r[1] for r in rows], [r[0] for r in rows[1:]])):
                self.bar(C, a - .1, b + .1, lo + .2, lo + .36, .16)
                self.bar(C, a - .06, b + .06, hi - .24, hi - .1, .15)
                f.relief(C, s.box(a, lo + .36, b, hi - .24), .08, .08, "none")
                c, r = (a + b) / 2, (hi - .24 - lo - .36)
                if k == 0 and len(lights) > 1:
                    f.gable(C, c - .75, c + .75, lo + .36, r + .1, .08, .2)
                else:
                    for q, size in ((0, .24), (-.3, .17), (.3, .17)):
                        f.bump(C, c + q * (b - a), lo + .36 + r / 2, size, .08, .1, 6)
            self.bar(C, a - .1, b + .1, rows[0][0] - .28, rows[0][0] - .1, .15)
        for a, b in piers:
            self.post(B, a, b, head + .3, H - .8, .09)
        for h, name in strings:
            self.bar(name, 0, self.W, h, h + .12, .05)
        f.cornice(C, 0, self.W, H - .75, H - .15, .34, ends=True)
        for a, b, _ in tris:
            f.cornice(C, a - .15, b + .15, H - .72, H - .1, .46)
            f.box(C, a - .1, b + .1, H - .15, H + .25, -.35, .15, (0,))
        f.box(C, one[0] - .1, one[1] + .1, H - .15, H + .25, -.35, .15, (0,))
        self.bar(B, 0, self.W, H - .16, H, .03, -.4)
        for c in drains:
            f.box("iron", c - .05, c + .05, head, H - .9, 0, .12, (0, 4))

    def granite_door(self, z0, z1, top, a, b, word, wt, C="stone", G="granite", red="red"):
        """The red door of the flats between two granite piers, with the name of the house above."""
        self.zone(z0, z1, G, top, doors=[(a, b, red, False, .75)], wt=wt, board=(top - .62, top - .12, C), word=word, ink="iron", lh=.22, frame=red)
        for u, v in ((z0, a - .08), (b + .08, z1)):
            self.post(G, u + .02, v - .02, 0, top - .62, .08, C)
