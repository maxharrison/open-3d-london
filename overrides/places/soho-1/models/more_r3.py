"""Shapes that several houses of this folder share, on top of block.py."""
from block import *


def ell(c, half, h, rise, n=8):
    t = np.linspace(np.pi, 0, n + 1)
    return [(c + half * np.cos(q), h + rise * np.sin(q)) for q in t]


class K(Block):
    keep = ("lamp", "gold", "red", "green")

    def arch(self, x0, x1, h0, h1, rise=None, n=8):
        c, half = (x0 + x1) / 2, (x1 - x0) / 2
        rise = half if rise is None else rise
        return s.Polygon([(x0, h0), *ell(c, half, h1 - rise, rise, n), (x1, h0)])

    def ring(self, name, c, half, h, rise, w, d1, n=8, d0=0, sides="all"):
        self.f.relief(name, s.Polygon(ell(c, half + w, h, rise + w, n) + ell(c, half, h, rise, n)[::-1]), d0, d1, sides)

    def keystone(self, name, c, h0, h1, w, d1):
        self.f.relief(name, s.Polygon([(c - w * .36, h0), (c + w * .36, h0), (c + w * .5, h1), (c - w * .5, h1)]), 0, d1)

    def flat(self, name, shapes, d):
        for r in shapes:
            self.f.relief(name, r, d, d, "none")

    def stripes(self, name, segs, ys, high, d=.02):
        self.flat(name, [s.box(a, y - high / 2, b, y + high / 2) for a, b in segs for y in ys], d)

    def octagon(self, x0, x1, h0, h1, cut=.1):
        return s.Polygon([(x0 + cut, h0), (x1 - cut, h0), (x1, h0 + cut), (x1, h1 - cut), (x1 - cut, h1), (x0 + cut, h1), (x0, h1 - cut), (x0, h0 + cut)])

    def roofgable(self, face, s0, s1, h, rise, back, board, over=.25, bw=.26, out=.35, roof="slate", eaves=None):
        """A roof with its ridge at a right angle to the front, and boards along the gable."""
        f, c, half = self.f, (s0 + s1) / 2, (s1 - s0) / 2
        low, top = h - over * rise / half, h + rise
        ends, over, low = (over, low), over if eaves is None else eaves, low if eaves is None else h
        a, b, t = f.at(s0 - over, low, back), f.at(s1 + over, low, back), f.at(c, top + .08, back)
        A, B_, T_ = f.at(s0 - over, low, 0), f.at(s1 + over, low, 0), f.at(c, top + .08, 0)
        v = [[A, T_, t], [A, t, a], [B_, b, t], [B_, t, T_]]
        f.m.add(roof, [q if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else q[::-1] for q in v])
        tri = np.array([a, b, t])
        f.m.add(roof, [tri if np.dot(np.cross(b - a, t - a), f.normal) < 0 else tri[::-1]])
        f.relief(face, s.Polygon([(s0, h), (s1, h), (c, top)]), 0, 0, "none")
        over, low = ends
        for e in (s0 - over, s1 + over):
            f.beam(board, (e, low), (c, top), bw, out + .05, out / 2 - .02)

    def slope(self, name, x0, x1, top, low, out, thick=.12):
        """A small roof that stands out from the wall."""
        f = self.f
        f.m.hexa(name, [f.at(x0, low - thick, -.02), f.at(x0, low - thick, out), f.at(x1, low - thick, out), f.at(x1, low - thick, -.02),
                        f.at(x0, top, -.02), f.at(x0, low, out), f.at(x1, low, out), f.at(x1, top, -.02)])

    def bayslab(self, name, s0, s1, c, D, h0, h1, g=0.0):
        f = self.f
        p = [(s0 - g, -.02), (s0 + c - g * .4, D + g), (s1 - c + g * .4, D + g), (s1 + g, -.02)]
        f.m.hexa(name, [f.at(a, h, d) for h in (h0, h1) for a, d in p])

    def bay(self, name, s0, s1, c, D, h0, h1, rows, cols=2, bars=2, margin=.13, wood="sash"):
        """A bay with slanting sides. rows lists the lower and upper edge of the windows."""
        f = self.f
        P = lambda t, d: f.a + f.along * t + f.out * d
        q = [P(s0, 0), P(s0 + c, D), P(s1 - c, D), P(s1, 0)]
        for i in range(3):
            self.f = g = Front(self.m, q[i], q[i + 1], inside=P((s0 + s1) / 2, -5))
            L = g.length
            holes = [s.box(margin, a, L - margin, b) for a, b in rows]
            g.relief(name, s.box(0, h0, L, h1).difference(s.union_all(holes)), 0, 0, "none")
            for w in holes:
                self.pane(w, cols if i == 1 else 1, bars, wood)
                if i == 1:
                    x0, a, x1, b = w.bounds
                    g.box(name, (x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05, a, b, -.03, .02, (0, 1, 4))
        self.f = f

    def pane(self, w, cols, rows, wood="sash", d=-.03, glass="glass"):
        """Glass and bars in a bay, whose own wall is the frame."""
        f, (x0, a, x1, b) = self.f, w.bounds
        f.relief(glass, w, d, d, "none")
        bars = [s.box(x0 + (x1 - x0) * k / cols - .02, a, x0 + (x1 - x0) * k / cols + .02, b) for k in range(1, cols)]
        self.flat(wood, bars + [s.box(x0, a + (b - a) * k / rows - .03, x1, a + (b - a) * k / rows + .03) for k in range(1, rows)], d + .02)

    def frame(self, name, w, width, d=.03):
        self.f.relief(name, w.buffer(width, join_style="mitre").difference(w), d, d, "none")

    def leaf(self, w, wall, leaf, glazed=True, d=-.25):
        """A door in few triangles."""
        x0, a, x1, b = w.bounds
        self.f.reveal(wall, w, d, 0)
        p = s.box(x0 + .14, a + (.8 if glazed else 2.1), x1 - .14, b - .12)
        self.f.relief(leaf, w.difference(p), d, d, "none")
        self.f.relief("clear" if glazed else "glass", p, d, d, "none")

    def attic(self, c, half, h0, h1, d0, d1, wall):
        """A plain dormer."""
        f = self.f
        f.box(wall, c - half, c + half, h0, h1, d0, d1, (0, 1, 4))
        f.relief("glass", s.box(c - half + .12, h0 + .45, c + half - .12, h1 - .1), d1 + .01, d1 + .01, "none")
        self.flat(wall, [s.box(c - .04, h0 + .45, c + .04, h1 - .1)], d1 + .02)
        f.box("slate", c - half - .1, c + half + .1, h1, h1 + .12, d0, d1 + .12, (0, 4))

    def stacks(self, name, H, pick=None):
        """Chimneys without pots."""
        f, W = self.f, self.W
        for k, q in enumerate(self.j["chimneys"]):
            if pick is None or k in pick:
                a, b = (0, .5) if q["side"] == "left" else (W - .5, W)
                f.box(name, a, b, H - .35, q["top"], -max(q["to"], q["from_front"] + .8), -q["from_front"], (0,))

    def teeth(self, name, w, wide, more, n, d1, top=.3):
        """A frame of long and short blocks round a window."""
        x0, h0, x1, h1 = w.bounds
        step = (h1 + top - h0) / n
        blocks = [s.box(x0 - wide - more * (k % 2 == 0), h0 + k * step, x1 + wide + more * (k % 2 == 0), h0 + (k + 1) * step) for k in range(n)]
        self.f.relief(name, s.union_all(blocks).difference(w), d1, d1, "none")

    def crown(self, name, c, half, h, rise, wide, more, n, d1):
        """A round arch of long and short blocks."""
        pts, t = [], np.linspace(np.pi, 0, n + 1)
        for k in range(n):
            r = wide + more * (k % 2 == 0)
            pts += [(c + (half + r) * np.cos(q), h + (rise + r) * np.sin(q)) for q in (t[k], t[k + 1])]
        self.f.relief(name, s.Polygon(pts + ell(c, half, h, rise, n)[::-1]).buffer(0), d1, d1, "none")

    def rough(self, name, x0, x1, h0, h1, d1, line="in", step=.42):
        """A pier of big blocks."""
        self.f.box(name, x0, x1, h0, h1, 0, d1, (0, 4))
        n = max(1, round((h1 - h0) / step))
        self.flat(line, [s.box(x0, h0 + k * (h1 - h0) / n - .018, x1, h0 + k * (h1 - h0) / n + .018) for k in range(1, n)], d1 + .006)
