"""Closed solids for the dock cranes. A point is (r, f, h): metres right of the crane's middle, towards its jib, and up."""

import numpy as np
import shapely as s
from kit import Model

STEEL = {"steel": (0x596168, .15, .6), "dark": (0x26292c, .1, .8), "glass": (0x8b9ba6, .3, .15), "stone": (0x8b857b, 0, .9)}


class Crane(Model):
    def solid(self, name, low, high):
        """Join two rings of equally many points. Both ends are closed."""
        a, b = (np.asarray(q, float)[:, [0, 2, 1]] * (1, 1, -1) for q in (low, high))
        n, t = len(a), []
        for i in range(n):
            j = (i + 1) % n
            t += [[a[i], a[j], b[j]], [a[i], b[j], b[i]]]
        for ring, flip in ((a, True), (b, False)):
            t += [[ring[0], ring[i], ring[i + 1]][::-1 if flip else 1] for i in range(1, n - 1)]
        t = np.array(t)
        t = t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6]
        c = t.mean((0, 1))
        volume = np.einsum("ij,ij->", t[:, 0] - c, np.cross(t[:, 1] - c, t[:, 2] - c))
        self.add(name, t if volume > 0 else t[:, ::-1])

    def box(self, name, r0, r1, f0, f1, h0, h1):
        ring = [(r0, f0), (r1, f0), (r1, f1), (r0, f1)]
        self.solid(name, [(*q, h0) for q in ring], [(*q, h1) for q in ring])

    def plan(self, name, rf, h0, h1):
        """A convex outline seen from above, pushed up."""
        self.solid(name, [(*q, h0) for q in rf], [(*q, h1) for q in rf])

    def side(self, name, fh, r0, r1):
        """Push a flat outline (f, h), seen from the side, across the crane."""
        p = s.geometry.polygon.orient(s.Polygon(fh))
        ring = np.asarray(p.exterior.coords)[:-1]
        at = lambda q, r: (r, q[1], -q[0])
        t = []
        for a, b in zip(ring, np.roll(ring, -1, axis=0)):
            t += [[at(a, r1), at(b, r0), at(b, r1)], [at(a, r1), at(a, r0), at(b, r0)]]
        for q in s.get_parts(s.constrained_delaunay_triangles(p)):
            c = np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3]
            t += [[at(v, r0) for v in c[::-1]], [at(v, r1) for v in c]]
        self.add(name, t)

    def tube(self, name, a, b, r0, r1=None, n=4, turn=None):
        """A round or square bar. With 4 sides, r0 is half its width."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (0, 0, 1)); u /= np.linalg.norm(u)
        v, k = np.cross(d, u), 2 ** .5 if n == 4 else 1
        t = (np.arange(n) + (.5 if turn is None else turn)) * 2 * np.pi / n
        ring = np.cos(t)[:, None] * u + np.sin(t)[:, None] * v
        self.solid(name, a + ring * r0 * k, b + ring * (r0 if r1 is None else r1) * k)

    def path(self, name, points, r):
        for a, b in zip(points, points[1:]):
            self.tube(name, a, b, r)

    def footing(self, e, n):
        """A stone pier under a foot. It shows only where the ground drops towards the water."""
        self.box("stone", e - 1.15, e + 1.15, n - .36, n + .36, -7, -.03)

    def disc(self, name, r, f, h, radius, half, n=12):
        self.tube(name, (r - half, f, h), (r + half, f, h), radius, n=n)


def mix(a, b, t):
    return tuple(np.asarray(a, float) + (np.asarray(b, float) - a) * t)
