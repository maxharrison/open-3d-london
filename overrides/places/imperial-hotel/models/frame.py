"""The frame that the two scripts beside this file draw in. u goes along the front from left to right, v goes into the building and z is
above sea level, all in metres."""

import numpy as np
import shapely as s

from kit import Front, Model


class Place(Model):
    """x is u, y is z and z is -v until the model is saved."""
    def __init__(self, materials, zero, towards, level):
        """zero is the place of u = v = 0 and towards a place along u, in British National Grid. level is the height of y = 0."""
        super().__init__(materials)
        self.zero, self.level = np.array(zero, float), level
        way = np.array(towards, float) - self.zero
        self.along = way / np.linalg.norm(way)
        self.back = np.array([-self.along[1], self.along[0]])

    def plan(self, ring):
        """Places of the map as (u, v)."""
        q = np.asarray(ring, float) - self.zero
        return np.stack([q @ self.along, q @ self.back], -1)

    def flat(self, name, shape, z, up=True):
        """A level face, seen from above, or from below. z is a height, or a height for each place."""
        for part in s.get_parts(shape):
            if part.geom_type == "Polygon" and part.area > 1e-4:
                t = np.array([np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3]
                              for q in s.get_parts(s.constrained_delaunay_triangles(part))])
                h = z(t[..., 0], t[..., 1]) if callable(z) else np.broadcast_to(z, t.shape[:2])
                t = np.stack([t[..., 0], h, -t[..., 1]], -1)
                self.add(name, t if up else t[:, ::-1])

    def sides(self, name, shape, z0, z1):
        """The walls round a shape and round its yards."""
        for part in s.get_parts(shape):
            part = s.geometry.polygon.orient(part)
            for ring in (part.exterior, *part.interiors):
                self.sweep(name, np.asarray(ring.coords)[:-1], [(0, z0), (0, z1)], True)

    def block(self, name, shape, z0, z1, top=None):
        self.sides(name, shape, z0, z1)
        self.flat(top or name, shape, z1)

    def face(self, name, points, look):
        """A flat face with three or four corners (u, v, z) that looks the given way."""
        p = np.array([(u, z, -v) for u, v, z in points], float)
        t = p[[[0, 1, 2], [0, 2, 3]]] if len(p) == 4 else p[None]
        way = np.array([look[0], look[2], -look[1]])
        self.add(name, t if np.dot(np.cross(p[1] - p[0], p[-1] - p[0]), way) > 0 else t[:, ::-1])

    def sweep(self, name, path, profile, closed=False, ends=False):
        """Run a moulding along a line of (u, v). The outside is on the right. profile lists (out, z), and goes up where it faces out."""
        path, n = np.asarray(path, float), len(path)
        way = np.roll(path, -1, axis=0) - path
        way /= np.linalg.norm(way, axis=1)[:, None]
        right = np.stack([way[:, 1], -way[:, 0]], -1)
        before = np.roll(right, 1, axis=0)
        if not closed:
            before[0], right[-1] = right[0], right[-2]
        out = (before + right) / (1 + (before * right).sum(1))[:, None]
        rows = [np.stack([path[:, 0] + d * out[:, 0], np.full(n, z), -path[:, 1] - d * out[:, 1]], -1) for d, z in profile]
        a = np.arange(n if closed else n - 1)
        b = (a + 1) % n
        for low, high in zip(rows, rows[1:]):
            quads = np.concatenate([np.stack([low[a], low[b], high[b]], 1), np.stack([low[a], high[b], high[a]], 1)])
            size = np.linalg.norm(np.cross(quads[:, 1] - quads[:, 0], quads[:, 2] - quads[:, 0]), axis=1)
            self.add(name, quads[size > 1e-6])
        if ends:
            across = np.stack(rows, 1)
            shape = s.Polygon([(d, z) for d, z in profile])
            index = {(round(d, 4), round(z, 4)): k for k, (d, z) in enumerate(profile)}
            for q in s.get_parts(s.constrained_delaunay_triangles(shape)):
                k = [index[round(x, 4), round(y, 4)] for x, y in s.geometry.polygon.orient(q).exterior.coords[:3]]
                self.add(name, [across[0][k[::-1]], across[-1][k]])

    def box(self, name, u0, v0, u1, v1, z0, z1, skip=(0,)):
        self.hexa(name, [(u0, z0, -v0), (u1, z0, -v0), (u1, z0, -v1), (u0, z0, -v1),
                         (u0, z1, -v0), (u1, z1, -v0), (u1, z1, -v1), (u0, z1, -v1)], skip)

    def lathe(self, name, u, v, rings, sides, start=0, squash=1):
        """Turn a profile of (radius, z) about an upright axis."""
        t = start + np.arange(sides) * 2 * np.pi / sides
        rows = [np.stack([u + r * np.cos(t), np.full(sides, z), -v - r * squash * np.sin(t)], -1) for r, z in rings]
        for low, high in zip(rows, rows[1:]):
            a, b, c, d = low, np.roll(low, -1, 0), np.roll(high, -1, 0), high
            quads = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
            size = np.linalg.norm(np.cross(quads[:, 1] - quads[:, 0], quads[:, 2] - quads[:, 0]), axis=1)
            self.add(name, quads[size > 1e-6])

    def front(self, a, b, inside):
        """A wall for the helpers of kit.py, where s is the distance from a in metres and h is z."""
        return Front(self, a, b, inside)

    def finish(self, path, point):
        """Turn the model to the map and save it."""
        turn = np.stack([self.along, self.back], 1)
        for parts in self.tris.values():
            for k, t in enumerate(parts):
                e = np.stack([t[..., 0], -t[..., 2]], -1) @ turn.T + self.zero - point
                t = np.stack([e[..., 0], t[..., 1] - self.level, -e[..., 1]], -1).round(3)
                parts[k] = t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6]
        self.save(path)
