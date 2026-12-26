"""Parts shared by the four models of the Royal Observatory. A plan is in a frame (u, v) turned against the grid.
Plan rings run anticlockwise, so the outside is on the right of every side."""
import numpy as np
import shapely as s
from kit import Front, Model


class Site(Model):
    def __init__(self, materials, point, origin, angle):
        super().__init__(materials)
        c, k = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        self.turn, self.shift = np.array([[c, -k], [k, c]]), np.subtract(origin, point)

    def add(self, name, tris):
        t = np.asarray(tris, float).reshape(-1, 3, 3).round(3)
        super().add(name, t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6])

    def xy(self, q):
        return np.asarray(q, float) @ self.turn.T + self.shift

    def p(self, u, v, h):
        e, n = self.xy((u, v))
        return np.array([e, h, -n])

    def front(self, a, b):
        """The facade from a to b, with the outside on the right. s starts at a."""
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        return Front(self, self.xy(a), self.xy(b), self.xy(a + [-d[1], d[0]]))

    def sides(self, ring):
        return [self.front(a, b) for a, b in zip(ring, [*ring[1:], ring[0]])]

    def face(self, name, *corners):
        """A flat face from (u, v, h) corners, anticlockwise from outside."""
        c = [self.p(*q) for q in corners]
        self.add(name, [[c[0], c[i], c[i + 1]] for i in range(1, len(c) - 1)])

    def deck(self, name, shape, h, down=False):
        for g in s.get_parts(shape):
            for t in s.get_parts(s.constrained_delaunay_triangles(g)):
                f = [self.p(*q, h) for q in list(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                self.add(name, [f[::-1] if down else f])

    def extrude(self, name, shape, y0, y1, top=None, bottom=False, lid=True):
        for g in s.get_parts(shape):
            g = s.geometry.polygon.orient(g)
            for ring in (g.exterior, *g.interiors):
                c = np.array(ring.coords)
                for a, b in zip(c, c[1:]):
                    self.face(name, (*a, y0), (*b, y0), (*b, y1), (*a, y1))
            if lid:
                self.deck(top or name, g, y1)
            if bottom:
                self.deck(name, g, y0, True)

    def block(self, name, u0, v0, u1, v1, y0, y1, top=None, bottom=False):
        self.extrude(name, s.box(u0, v0, u1, v1), y0, y1, top, bottom)

    def sweep(self, name, ring, profile, closed=True):
        """Run a moulding (out, height) along a ring, with mitred corners."""
        c = np.array(ring, float)
        d = np.roll(c, -1, 0) - c
        n = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]
        back = np.roll(n, 1, 0)
        if not closed:
            back[0], n[-1] = n[0], n[-2]
        k = n + back
        k /= (k * n).sum(1)[:, None]
        for i in range(len(c) - (not closed)):
            j = (i + 1) % len(c)
            for a, b in zip(profile, profile[1:]):
                self.face(name, *((*(c[x] + q[0] * k[x]), q[1]) for x, q in ((i, a), (j, a), (j, b), (i, b))))

    def band(self, name, ring, y0, y1, d, closed=True):
        self.sweep(name, ring, [(0, y0), (d, y0), (d, y1), (0, y1)], closed)

    def parapet(self, name, shape, y0, y1, t, roof, top=None):
        """The inside of a parapet with its top, and the flat roof behind."""
        inner = shape.buffer(-t, join_style="mitre")
        self.deck(top or name, shape.difference(inner), y1)
        for g in s.get_parts(inner):
            c = np.array(s.geometry.polygon.orient(g).exterior.coords)
            for a, b in zip(c, c[1:]):
                self.face(name, (*b, y0), (*a, y0), (*a, y1), (*b, y1))
        self.deck(roof, inner, y0)

    def quoins(self, name, before, corner, after, y0, y1, long=.65, short=.43, step=.3, d=.05, skip=()):
        """Corner stones, long and short in turn on both walls. skip leaves out the wall 0 before or 1 after the corner."""
        n = max(1, round((y1 - y0) / step))
        t = (y1 - y0) / n
        f = [self.front(before, corner), self.front(corner, after)]
        bend = np.arccos(np.clip(np.dot(f[0].along, f[1].along), -1, 1))
        ext = d * np.tan(bend / 2)
        for i, w in enumerate(f):
            if i in skip:
                continue
            at = (lambda a, b: (w.length - b, w.length + ext if a == 0 else w.length - a)) if i == 0 else (lambda a, b: (-ext if a == 0 else a, b))
            w.box(name, *at(0, short), y0, y1, 0, d, (0, 4, 3 if i == 0 else 5))
            for k in range(n):
                if (k + i) % 2 == 0:
                    w.box(name, *at(short, long), y0 + k * t + .015, y0 + (k + 1) * t - .015, 0, d, (4, 3 if i == 0 else 5))

    def lathe(self, name, u, v, rings, sides=12, turn=0):
        """Turn a profile of (radius, height), from the bottom up, about an upright axis."""
        t = np.arange(sides + 1) * 2 * np.pi / sides + turn
        rows = [np.array([self.p(u + r * np.cos(a), v + r * np.sin(a), h) for a in t]) for r, h in rings]
        for (r0, _), (r1, _), low, high in zip(rings, rings[1:], rows, rows[1:]):
            if r0 > 1e-6:
                self.add(name, np.stack([low[:-1], low[1:], high[1:]], 1))
            if r1 > 1e-6:
                self.add(name, np.stack([low[:-1], high[1:], high[:-1]], 1))

    def ball(self, name, u, v, h, r, sides=12, rows=7):
        t = np.linspace(-np.pi / 2, np.pi / 2, rows + 1)
        self.lathe(name, u, v, [(0 if i in (0, rows) else r * np.cos(a), h + r * np.sin(a)) for i, a in enumerate(t)], sides)

    def bell(self, name, u, v, profile, h, ribs=(), size=.045):
        """A square dome. profile lists (half width, height). ribs are lead rolls, at distances from the middle of each side."""
        for (w0, y0), (w1, y1) in zip(profile, profile[1:]):
            for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0)):
                q = lambda e, w, y: (u + a * w - b * w * e, v + b * w + a * w * e, h + y)
                self.face(name, q(-1, w0, y0), q(1, w0, y0), q(1, w1, y1), q(-1, w1, y1))
        ws, ys = np.array(profile).T
        for x in ribs:
            # Each roll climbs in its own upright plane until it meets the hip.
            path = [(w, y) for w, y in profile if w > abs(x) + .02]
            i = len(path)
            if i < len(profile):
                f = (path[-1][0] - abs(x)) / (path[-1][0] - ws[i])
                path.append((abs(x), path[-1][1] + f * (ys[i] - path[-1][1])))
            for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0)):
                q = lambda e, w, y: self.p(u + a * w - b * e, v + b * w + a * e, h + y)
                self.roll(name, [(q(x - size, w, y), q(x, w + size, y + size), q(x + size, w, y)) for w, y in path])
        for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            rows = []
            for w, y in profile:
                e = size * 1.2
                x = [self.p(u + a * w, v + b * (w - e), h + y), self.p(u + a * (w + size), v + b * (w + size), h + y + size),
                     self.p(u + a * (w - e), v + b * w, h + y)]
                rows.append(x if a * b > 0 else x[::-1])
            self.roll(name, rows)

    def roll(self, name, rows):
        """A ridge through rows of three points: left foot, crest and right foot, seen from outside."""
        t = []
        for a, b in zip(rows, rows[1:]):
            for i in (0, 1):
                t += [[a[i], a[i + 1], b[i + 1]], [a[i], b[i + 1], b[i]]]
        self.add(name, t)


def flat(w, name, x0, x1, y0, y1, d):
    w.box(name, x0, x1, y0, y1, d - .01, d, (0, 1, 3, 4, 5))


def sash(w, c, half, y0, y1, cols=3, rows=4, d=-.14, wood="stucco", reveal="brick:red", sill=True, glass="glass", frame=.07):
    """A white sash window in a plain opening. The shape is returned, to be cut from the wall."""
    shape = s.box(c - half, y0, c + half, y1)
    flat(w, glass, c - half, c + half, y0, y1, d)
    for x0, x1, a, b in ((c - half, c - half + frame, y0, y1), (c + half - frame, c + half, y0, y1),
                         (c - half + frame, c + half - frame, y0, y0 + frame), (c - half + frame, c + half - frame, y1 - frame, y1)):
        flat(w, wood, x0, x1, a, b, d + .05)
    for k in range(1, cols):
        x = c - half + 2 * half * k / cols
        flat(w, wood, x - .018, x + .018, y0 + frame, y1 - frame, d + .03)
    for k in range(1, rows):
        y, t = y0 + (y1 - y0) * k / rows, .035 if 2 * k == rows else .018
        flat(w, wood, c - half + frame, c + half - frame, y - t, y + t, d + .035)
    if reveal:
        w.reveal(reveal, shape, d, 0)
    if sill:
        w.box(wood, c - half - .08, c + half + .08, y0 - .12, y0, -.02, .09, (4,))
    return shape


def cut(w, name, y0, y1, holes=(), s0=0, s1=None, d=0):
    """A wall face with its openings left out."""
    w.relief(name, s.box(s0, y0, w.length if s1 is None else s1, y1).difference(s.union_all(list(holes))), d, d, "none")
