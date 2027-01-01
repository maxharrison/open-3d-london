"""What the three models of the main quad of University College London share: the frame, the windows and the walls. William Wilkins
designed the college in 1826.

u goes along the front from north to south, v goes away from Gower Street and z is above sea level, all in metres. u = v = 0 is the middle
of the dome. OSM gives the plan, the survey the roofs, and two photos of the portico, measured together with the survey, the heights
of all storeys."""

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


ZERO, TOWARDS, LEVEL = (529581.2, 182298.1), (529640.5, 182217.6), 27
FOOT = 21.6                                 # the foot of all walls. The lowest ground is at 23.7.
STONE, WALL, SHADE, GREEN, LEAD, GLASS, SASH, DARK, SLATE = "stone", "stone:wall", "stone:shade", "copper", "lead", "glass", "sash", "dark", "slate"
LOOKS = {STONE: (0xCDC7B8, 0, .85), WALL: (0xBDB6A6, 0, .9), SHADE: (0x8F897C, 0, .9), GREEN: (0x83AB95, 0, .75), LEAD: (0x767D81, 0, .7),
         GLASS: (0x39434A, .1, .2), SASH: (0xDAD8D0, 0, .7), DARK: (0x4A3F38, 0, .85), SLATE: (0x585E64, 0, .75)}
STRING, CAPITAL, CORNICE = 32.95, 39.05, 40.8        # the ledge over the ground floor, the top of the flat columns, and the top of the walls
LOW, MAIN, SMALL = (28.9, 31.4), (34.3, 37.0), (38.1, 39.2)


class Quad(Place):
    def __init__(self, near):
        super().__init__(LOOKS, ZERO, TOWARDS, LEVEL)
        self.near = near

    def wall(self, w, s0, s1, z0, z1, name=WALL, d=0):
        w.relief(name, s.box(s0, z0, s1, z1), d, d, "none")

    def window(self, w, c, half, floor, d=0, frame=True, hood=None, rows=4, cols=3):
        """A white sash window in a flat stone frame. hood is a shelf or a small pediment on two brackets."""
        z0, z1 = floor
        if not self.near:
            w.relief(GLASS, s.box(c - half, z0, c + half, z1), d + .05, d + .05, "none")
            return
        if frame:
            w.box(STONE, c - half - .22, c + half + .22, z0 - .12, z1 + .25, d, d + .1, (4,))
            w.box(STONE, c - half - .34, c + half + .34, z0 - .26, z0 - .1, d, d + .2, (4,))
            d += .12
        w.relief(SASH, s.box(c - half, z0, c + half, z1), d + .01, d + .01, "none")
        width, high = 2 * half / cols, (z1 - z0) / rows
        for i in range(cols):
            for k in range(rows):
                x, z = c - half + i * width, z0 + k * high
                b = .05 if k * 2 == rows else .03
                w.relief(GLASS, s.box(x + .03, z + b, x + width - .03, z + high - .03), d + .03, d + .03, "none")
        if hood:
            d = 0
            for q in (-1, 1):
                w.box(STONE, c + q * (half + .32) - .09, c + q * (half + .32) + .09, z1 - .15, z1 + .45, d, d + .24, (4,))
            w.box(STONE, c - half - .5, c + half + .5, z1 + .42, z1 + .6, d, d + .36, (4,))
            if hood == "gable":
                w.gable(STONE, c - half - .5, c + half + .5, z1 + .6, .42, d, d + .34)

    def grooves(self, w, s0, s1, zs, d=0):
        """The joints of the ground floor."""
        for z in zs if self.near else ():
            w.relief(SHADE, s.box(s0, z, s1, z + .07), d + .012, d + .012, "none")

    def pilaster(self, w, c, half=.45, z0=33.35, z1=CAPITAL, d=.14, foot=.25):
        w.box(STONE, c - half, c + half, z0, z1, 0, d, (0, 4))
        if self.near:
            w.box(STONE, c - half - .06, c + half + .06, z0 - .05, z0 + foot, 0, d + .07, (0, 4))
            w.box(STONE, c - half - .08, c + half + .08, z1 - .5, z1 - .38, 0, d + .06, (4,))
            w.box(STONE, c - half - .1, c + half + .1, z1 - .16, z1, 0, d + .1, (4,))

    def string(self, path, z=STRING, closed=False):
        """The ledge between the ground floor and the main floor, along a line of places with the building on the left."""
        if self.near:
            self.sweep(STONE, path, [(0, z - .32), (.12, z - .28), (.2, z - .08), (.2, z), (0, z + .05)], closed)
        else:
            self.sweep(STONE, path, [(0, z - .32), (.2, z - .1), (.2, z), (0, z + .02)], closed)

    def cornice(self, path, z=CORNICE, closed=False, depth=.62):
        """The entablature: a plain beam, small blocks and a shelf."""
        d = depth
        if not self.near:
            self.sweep(STONE, path, [(0, z - .6), (d, z - .3), (d, z), (0, z + .01)], closed)
            return
        self.sweep(STONE, path, [(.05, z - 1.7), (.1, z - 1.68), (.1, z - 1.2), (.16, z - 1.16), (.06, z - 1.08), (.06, z - .72), (.18, z - .66), (.18, z - .4),
                                 (d - .1, z - .34), (d - .06, z - .16), (d, z - .1), (d, z), (0, z + .02)], closed)
        path = [np.asarray(q, float) for q in path]
        for a, b in zip(path, [*path[1:], path[0]] if closed else path[1:]):
            long = np.linalg.norm(b - a)
            along = (b - a) / long
            out = np.array([along[1], -along[0]])
            w = self.front(a, b, a - out * 5)
            n = int(long / .42)
            for k in range(n):
                c = (k + .5) * long / n
                w.box(STONE, c - .11, c + .11, z - .6, z - .38, .16, .34, (1, 4))

    def hip(self, name, ring, eave, ridge, inset):
        """A roof that rises from all sides of a shape to a flat top."""
        shape = s.geometry.polygon.orient(s.Polygon(ring))
        path = np.asarray(shape.exterior.coords)[:-1]
        self.sweep(name, path, [(0, eave), (-inset, ridge)], True)
        self.flat(name, shape.buffer(-inset, join_style="mitre"), ridge)

    def ridge(self, name, u0, v0, u1, v1, eave, top, ends=None):
        """A roof with two slopes. Its ridge runs along the longer side."""
        if u1 - u0 > v1 - v0:
            v = (v0 + v1) / 2
            self.face(name, [(u0, v0, eave), (u1, v0, eave), (u1, v, top), (u0, v, top)], (0, -1, 1))
            self.face(name, [(u0, v1, eave), (u1, v1, eave), (u1, v, top), (u0, v, top)], (0, 1, 1))
            for u, q in ((u0, -1), (u1, 1)):
                self.face(ends or name, [(u, v0, eave), (u, v1, eave), (u, v, top)], (q, 0, 0))
        else:
            u = (u0 + u1) / 2
            self.face(name, [(u0, v0, eave), (u0, v1, eave), (u, v1, top), (u, v0, top)], (-1, 0, 1))
            self.face(name, [(u1, v0, eave), (u1, v1, eave), (u, v1, top), (u, v0, top)], (1, 0, 1))
            for v, q in ((v0, -1), (v1, 1)):
                self.face(ends or name, [(u0, v, eave), (u1, v, eave), (u, v, top)], (0, q, 0))

    # What the two wings share. q is -1 for the north and 1 for the south.
    def rows(self, w, cs, floors, half=.55, hood="shelf", frame=True):
        """Windows above each other at every place in cs. Every third window of the main floor has a small gable, if hood says so."""
        for k, c in enumerate(cs):
            for floor in floors:
                top = None if floor is not MAIN or not frame else "gable" if hood == "mixed" and k % 3 == 1 else "shelf"
                self.window(w, c, half if floor is not SMALL else .42, floor, hood=top, frame=frame, rows=2 if floor is SMALL else 4, cols=3 if half < .8 else 4)

    def stone_front(self, a, b, inside, cs, floors, hood="shelf", flat=True, z=CORNICE):
        """A front in the style of the quad from a to b, with the building on the left."""
        w = self.front(a, b, inside)
        long = w.length
        self.wall(w, 0, long, FOOT, z - .3)
        self.grooves(w, 0, long, (28.4, 28.95, 29.5, 30.05, 30.6, 31.15, 31.7))
        if self.near:
            w.box(STONE, 0, long, FOOT, 27.9, 0, .12, (0, 3, 4, 5))
            w.box(STONE, 0, long, 33.0, 33.35, 0, .1, (3, 4, 5))
        self.rows(w, cs, floors, hood=hood)
        if flat and len(cs) > 1:
            for c, e in zip(cs, cs[1:]):
                if e - c < 5:
                    self.pilaster(w, (c + e) / 2, .4)
        return w

    def pavilion(self, u0, v0, u1, v1, faces):
        """A corner tower of the fronts on Gower Street, with an attic above the cornice. faces lists the open sides: s, n, w and e of u and v,
        as (first place, second place)."""
        top, eave = 44.4, 41.6
        shape = s.box(u0, v0, u1, v1)
        path = np.asarray(s.geometry.polygon.orient(shape).exterior.coords)[:-1]
        self.sides(WALL, shape, FOOT, top - .3)
        self.flat(SLATE, shape, top - .1)
        self.string(path, 33.0, True)
        self.cornice(path, eave, True, .7)
        self.sweep(STONE, path, [(0, top - .5), (.25, top - .35), (.25, top - .2), (.08, top - .18), (.08, top), (-.4, top), (-.4, top - .15)] if self.near else [(0, top - .4), (.2, top - .2), (.2, top), (0, top)], True)
        for a, b in faces:
            w = self.front(a, b, ((u0 + u1) / 2, (v0 + v1) / 2))
            long = w.length
            self.grooves(w, 0, long, (28.4, 28.95, 29.5, 30.05, 30.6, 31.15, 31.7))
            self.window(w, long / 2, .62, (29.0, 31.5))
            self.window(w, long / 2, .62, (34.1, 37.0), hood="shelf")
            self.window(w, long / 2, .55, (42.5, 43.5), rows=2)
            self.window(w, long / 2, .6, (40.35, 40.75), frame=False, rows=1, d=.1)
            if self.near:
                w.box(STONE, 0, long, FOOT, 27.9, 0, .12, (0, 4))
                for x in (.5, 1.55, long - 1.55, long - .5):
                    self.pilaster(w, x, .36, 33.3, 39.8)
                for x in (.7, long - .7):
                    w.box(STONE, x - .55, x + .55, eave, top - .5, 0, .08, (0, 4))

    def lodge(self, u0, u1, v0, v1):
        """A lodge of dark brick at the gate, with a hipped roof and a white turret with a clock."""
        shape, eave, apex = s.box(u0, v0, u1, v1), 30.9, 32.2
        self.sides(DARK, shape, FOOT, eave)
        self.hip(SLATE, shape.buffer(.55, join_style="mitre").exterior.coords[:-1], eave - .1, apex, 2.6)
        self.flat(SLATE, shape.buffer(.55, join_style="mitre"), eave - .1, False)
        c, d = (u0 + u1) / 2, (v0 + v1) / 2
        self.box(SASH, c - .75, d - .75, c + .75, d + .75, apex - .5, 33.55, (0,))
        self.box(SLATE, c - .9, d - .9, c + .9, d + .9, 33.55, 33.75)
        ring = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            w = self.front(a, b, (c, d))
            if self.near:
                for x in (w.length * .27, w.length * .73):
                    w.relief(SASH, w.opening(x, .62, 27.2, 30.0, True, 8), .03, .03, "none")
                    for i in range(3):
                        for k in range(4):
                            w.relief(GLASS, s.box(x - .55 + i * .38, 27.35 + k * .55, x - .22 + i * .38, 27.84 + k * .55), .05, .05, "none")
                m = self.front(np.add(a, 0), b, (c, d))
                mid = np.array([c, d]) + np.array(m.out) * .75
                f = self.front(mid - m.along, mid + m.along, (c, d))
                f.relief(STONE, s.Point(1, 32.75).buffer(.5, quad_segs=4), .03, .03, "none")
                f.box(DARK, .98, 1.02, 32.75, 33.1, .03, .06, (4,))
                f.box(DARK, 1, 1.26, 32.73, 32.77, .03, .06, (4,))
            else:
                w.relief(GLASS, s.box(1, 27.6, w.length - 1, 29.4), .05, .05, "none")

    def observatory(self, u, v):
        """A small round observatory. No photo shows it from near by."""
        n = 24 if self.near else 8
        self.lathe(WALL, u, v, [(2.35, FOOT), (2.35, 28.9)], n)
        self.lathe(STONE, u, v, [(2.35, 28.7), (2.55, 28.85), (2.55, 29.0), (2.3, 29.05)], n)
        self.lathe(GREEN, u, v, [(2.3, 29.05), (2.05, 29.5), (1.3, 29.95), (0, 30.15)] if self.near else [(2.3, 29.05), (1.6, 29.8), (0, 30.15)], n)
        if self.near:
            w = self.front((u, v - 2.32), (u + 1, v - 2.32), (u, v))
            w.box(STONE, -.75, .75, FOOT, 28.75, 0, .14, (0, 4))
            w.relief(DARK, s.box(-.5, 27.05, .5, 28.6), .16, .16, "none")


def middle(m, gate, q):
    """The narrow part between the two towers, set back a little, with tall windows under an arch."""
    x = gate + q * 1.0
    m.box(WALL, min(x, x + q * 7), -74.2, max(x, x + q * 7), -70.1, FOOT, 43.7, (0,))
    w = m.front((x, -74.1), (x, -70.2), (x + q * 4, -72))
    c = w.length / 2
    for half, shift in ((.42, 0), (.2, -.85), (.2, .85)):
        for floor in ((33.6, 36.6), (37.8, 40.2)):
            m.window(w, c + shift, half, floor, frame=False, cols=2 if half > .3 else 1)
    if m.near:
        w.relief(SASH, w.opening(c, 1.15, 41.1, 42.25, True, 10), .02, .02, "none")
        w.relief(GLASS, w.opening(c, 1.05, 41.2, 42.15, True, 10), .04, .04, "none")
        ring = w.opening(c, 1.35, 33.4, 42.5, True, 10)
        w.relief(STONE, ring.difference(w.opening(c, 1.17, 33.4, 42.32, True, 10)), 0, .1)
        w.box(STONE, 0, w.length, 43.4, 43.7, 0, .16, (0, 4))
    m.box(STONE, *((gate, -74.1, x, -70.2) if x > gate else (x, -74.1, gate, -70.2)), FOOT, 33.2, (0,))


def raised(m, u0, u1, v, cs):
    """The part of the long front with flat columns and an attic."""
    m.box(WALL, u0, v - .5, u1, v + 4, FOOT, 43.9, (0,))
    path = [(u0, v), (u0, v - .5), (u1, v - .5), (u1, v)]
    m.string(path)
    m.cornice(path)
    m.sweep(STONE, path, [(0, 43.5), (.22, 43.6), (.22, 43.9), (0, 43.92)])
    w = m.front((u0, v - .5), (u1, v - .5), (u0, 0))
    m.grooves(w, 0, u1 - u0, (28.4, 28.95, 29.5, 30.05, 30.6, 31.15, 31.7))
    m.rows(w, cs, (LOW, MAIN, SMALL))
    for x in (.45, 1.1, 3.2, 3.85, 6.15, 6.8, 8.9, 9.55) if m.near else ():
        m.pilaster(w, x, .27)


def bow(m, u, v, r, q):
    """A round bay on the quad, as high as the wing."""
    n = 14 if m.near else 7
    t = np.linspace(-np.pi / 2, np.pi / 2, n + 1)
    path = [(u - q * r * np.cos(a), v + q * -r * np.sin(a)) for a in t]
    m.sweep(WALL, path, [(0, FOOT), (0, CORNICE - .3)])
    m.string(path)
    m.cornice(path)
    for a, b in zip(path, path[1:]):
        m.face(SLATE, [(*a, CORNICE), (*b, CORNICE), (u + q * .5, v, 43.6)], (a[0] - u, a[1] - v, 6))
    for k in range(1, n, 3) if m.near else ():
        a, b = path[k], path[k + 1]
        w = m.front(a, b, (u, v))
        for floor in (LOW, MAIN):
            m.window(w, w.length / 2, .36, floor, frame=False, cols=2)
        m.window(w, w.length / 2, .32, SMALL, frame=False, rows=2, cols=2)
