"""Shared by the houses around Trafalgar Square: curved fronts, windows, balustrades and roofs.

A plan is in metres from an origin, in axes of its own: x and y, anticlockwise. A front runs with its outside on the
right, so an outline goes round anticlockwise. s is along the front, h up and d out of the wall."""

import numpy as np
import shapely as s
from kit import Front


def finish(model, origin, turn, point, lift, path):
    """Turn a plan by turn degrees round its origin, raise it by lift and write it from its point."""
    c, t = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    for parts in model.tris.values():
        for k, p in enumerate(parts):
            x, h, z = np.moveaxis(p, -1, 0)
            parts[k] = np.stack([origin[0] - point[0] + x * c + z * t, h + lift, -(origin[1] - point[1] + x * t - z * c)], -1)
    model.save(path)


class Straight(Front):
    """A front from a to b, with s = 0 at a."""
    def __init__(self, model, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        super().__init__(model, a, b, a + d / 2 + [-d[1], d[0]])


class Arc(Straight):
    """A front on a circle. s = 0 lies at an angle in degrees, seen from the centre. The outside of a hollow front looks
    at the centre."""
    def __init__(self, model, centre, radius, angle, hollow=True, step=1.3):
        self.centre, self.radius, self.angle, self.turn, self.step = np.asarray(centre, float), radius, np.radians(angle), -1 if hollow else 1, step
        super().__init__(model, self.plan(0), self.plan(.01))

    def plan(self, x, d=0):
        a = self.angle + self.turn * np.asarray(x, float) / self.radius
        return self.centre + ((self.radius + self.turn * d) * np.array([np.cos(a), np.sin(a)])).T

    def at(self, x, h, d):
        if not hasattr(self, "unit"):
            return super().at(x, h, d)
        e = self.plan(x, d)
        return np.array([e[0], h, -e[1]])

    def map(self, sh, d):
        sh = np.asarray(sh, float)
        a = self.angle + self.turn * sh[..., 0] / self.radius
        r = self.radius + self.turn * d
        return np.stack([self.centre[0] + r * np.cos(a), sh[..., 1], -self.centre[1] - r * np.sin(a)], -1)

    def cuts(self, a, b):
        return np.linspace(a, b, max(1, round((b - a) / self.step)) + 1)

    def relief(self, name, shape, d0, d1, sides="all", face=True):
        x0, _, x1, _ = shape.bounds if not shape.is_empty else (0, 0, 0, 0)
        if x1 - x0 < 1.6 * self.step:
            return super().relief(name, shape, d0, d1, sides, face)
        if face:
            q = self.cuts(x0, x1)
            for a, b in zip(q, q[1:]):
                super().relief(name, shape.intersection(s.box(a, -99, b, 99)), d0, d1, "none")
        if sides != "none":
            super().relief(name, s.segmentize(shape, self.step), d0, d1, sides, False)

    def sweep(self, name, profile, s0, s1, ends=True):
        q = self.cuts(s0, s1)
        for a, b in zip(q, q[1:]):
            super().sweep(name, profile, a, b, False)
        if ends:
            # The ends are those of a very short piece.
            for a, b, keep in ((s0, s0 + .01, 0), (s1 - .01, s1, 1)):
                before = {k: len(v) for k, v in self.m.tris.items()}
                super().sweep(name, profile, a, b, True)
                new = self.m.tris[name][before[name]:]
                self.m.tris[name][before[name]:] = [new[1 + keep]] if len(new) > 2 else []

    def lathe(self, name, s_, d, rings, sides=10, flutes=False, half=False):
        flat = self.local(s_)
        flat.lathe(name, 0, d, rings, sides, flutes, half)

    def local(self, x):
        """A straight front that touches this one at x."""
        a = self.angle + self.turn * x / self.radius
        along = self.turn * np.array([-np.sin(a), np.cos(a)])
        return Straight(self.m, self.plan(x), self.plan(x) + along)


def window(w, shape, depth=.22, cols=2, rows=4, bar=.08, sash="sash", glass="glass", wall="stone"):
    """The sides of an opening, glass and glazing bars."""
    w.reveal(wall, shape, -depth, 0)
    w.relief(glass, shape, -depth, -depth, "none")
    x0, y0, x1, y1 = shape.bounds
    if sash:
        w.relief(sash, shape.difference(shape.buffer(-.09, join_style="mitre")), -depth + .04, -depth + .04, "none")
        lines = [s.box(x0 + (x1 - x0) * k / cols - bar / 2, y0, x0 + (x1 - x0) * k / cols + bar / 2, y1) for k in range(1, cols)]
        lines += [s.box(x0, y0 + (y1 - y0) * k / rows - bar / 2, x1, y0 + (y1 - y0) * k / rows + bar / 2) for k in range(1, rows)]
        for line in lines:
            w.relief(sash, line.intersection(shape), -depth, -depth + .05, "none")


def segment(c, half, h0, h1, rise):
    """An opening with a low curved head."""
    t = np.linspace(-1, 1, 7)
    return s.Polygon([(c - half, h0), (c + half, h0), *((c + half * q, h1 - rise * q * q) for q in t[::-1])])


def frame(w, name, shape, width=.18, out=.08):
    """A flat raised band round an opening, and a sill."""
    x0, y0, x1, _ = shape.bounds
    band = shape.buffer(width, join_style="mitre").difference(shape).intersection(s.box(x0 - 9, y0, x1 + 9, 99))
    w.relief(name, band, 0, out, "all")
    w.box(name, x0 - width - .08, x1 + width + .08, y0 - .16, y0, 0, out + .1, (4,))


def face(w, name, s0, s1, h0, h1, holes=(), d=0):
    """A piece of wall with openings."""
    w.relief(name, s.box(s0, h0, s1, h1).difference(s.union_all(list(holes))), d, d, "none")


def moulding(model, name, line, profile, closed=False):
    """Run a profile of (out, h), from the bottom up, along a line in plan with mitred corners."""
    p = np.asarray(line, float)
    a = np.roll(p, 1, 0) if closed else np.vstack([p[0] * 2 - p[1], p[:-1]])
    b = np.roll(p, -1, 0) if closed else np.vstack([p[1:], p[-1] * 2 - p[-2]])
    one, two = p - a, b - p
    one, two = one / np.linalg.norm(one, axis=1)[:, None], two / np.linalg.norm(two, axis=1)[:, None]
    n = np.column_stack([one[:, 1] + two[:, 1], -one[:, 0] - two[:, 0]])
    n *= 2 / np.maximum((n * n).sum(1), .5)[:, None]
    rings = np.array([np.column_stack([p[:, 0] + n[:, 0] * d, np.full(len(p), h), -p[:, 1] - n[:, 1] * d]) for d, h in profile])
    if closed:
        rings = np.concatenate([rings, rings[:, :1]], 1)
    low, high = rings[:-1], rings[1:]
    q = [x.reshape(-1, 3) for x in (low[:, :-1], low[:, 1:], high[:, 1:], high[:, :-1])]
    model.add(name, np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[0], q[2], q[3]], 1)]))


def cover(model, name, shape, h, down=False):
    """A flat roof, or a ceiling. h can be a function of x and y."""
    at = h if callable(h) else lambda x, y: h
    for part in s.get_parts(shape):
        for t in s.get_parts(s.constrained_delaunay_triangles(part)) if part.geom_type == "Polygon" else ():
            c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
            model.add(name, [[(x, at(x, y), -y) for x, y in (c[::-1] if down else c)]])


def balusters(w, name, s0, s1, h0, h1, d, pitch=.48, solid=.6, bay=2.7):
    """A balustrade of a base, a rail, solid pieces and balusters between them."""
    t = h1 - h0
    w.sweep(name, [(d - .16, h0), (d + .16, h0), (d + .16, h0 + .16 * t), (d - .16, h0 + .16 * t)], s0, s1)
    w.sweep(name, [(d - .2, h1 - .16 * t), (d + .2, h1 - .16 * t), (d + .2, h1), (d - .2, h1), (d - .2, h1 - .16 * t)], s0, s1)
    n = max(1, round((s1 - s0) / bay))
    for k in range(n + 1):
        c = s0 + (s1 - s0) * k / n
        w.box(name, max(s0, c - solid / 2), min(s1, c + solid / 2), h0, h1 + .04, d - .18, d + .18, (0,))
    for k in range(n):
        a, b = s0 + (s1 - s0) * k / n + solid / 2, s0 + (s1 - s0) * (k + 1) / n - solid / 2
        many = max(1, int((b - a) / pitch))
        for j in range(many):
            w.lathe(name, a + (b - a) * (j + .5) / many, d, [(.07, h0 + .16 * t), (.13, h0 + .36 * t), (.07, h1 - .16 * t)], 4)


def tunnel(model, name, near, far):
    """The inside of a passage between two outlines, each as positions from one foot over the top to the other. near has
    its first foot on the left as seen from outside."""
    a, b = np.asarray(near, float), np.asarray(far, float)
    model.add(name, np.concatenate([np.stack([a[:-1], b[:-1], b[1:]], 1), np.stack([a[:-1], b[1:], a[1:]], 1)]))
