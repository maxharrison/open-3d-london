"""What the four models of the British Museum share: the frame, the columns, the windows and the roof lights.

u goes along the south front from west to east, v goes north into the building, and z is above sea level, all in metres. u = 0 is
the middle of the portico and v = 0 the front of the two wings. OSM gives the plan and the places of the columns."""

import numpy as np
import shapely as s

from kit import Front, Model

ZERO, TURN = np.array([530111.25, 181640.371]), np.radians(36.24)       # u = v = 0, and the way that u points
ALONG = np.array([np.cos(TURN), np.sin(TURN)])
BACK = np.array([-ALONG[1], ALONG[0]])
LEVEL = 26                                  # where the entries put y = 0
FOOT = 21.4                                 # the foot of all walls. The lowest ground is at 23.5.

STONE, WALL, SHADE, ROOF, GREEN, GLASS, SASH, IRON = "stone", "stone:wall", "stone:shade", "roof", "green", "glass", "sash", "iron"
LOOKS = {STONE: (0xCFC7B7, 0, .85), WALL: (0xB3A894, 0, .9), SHADE: (0x8C8374, 0, .9), ROOF: (0x747A7D, 0, .75), GREEN: (0x8CA690, 0, .8),
         GLASS: (0x3E484E, .1, .2), SASH: (0xC4C1B8, 0, .7), IRON: (0x222327, .1, .6)}


class Place(Model):
    """A model in the frame above. x is u, y is z and z is -v until it is saved."""
    def flat(self, name, shape, z, up=True):
        """A level face, seen from above, or from below."""
        for part in s.get_parts(shape):
            if part.geom_type == "Polygon" and part.area > 1e-4:
                t = np.array([np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3]
                              for q in s.get_parts(s.constrained_delaunay_triangles(part))])
                t = np.stack([t[..., 0], np.broadcast_to(z, t.shape[:2]), -t[..., 1]], -1)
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
        self.add(name, t if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), way) > 0 else t[:, ::-1])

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

    def bar(self, name, a, b, width, height=None):
        """A square bar between two points (u, v, z)."""
        a, b = (np.array([p[0], p[2], -p[1]], float) for p in (a, b))
        way = (b - a) / np.linalg.norm(b - a)
        side = np.cross(way, [0, 1, 0]) if abs(way[1]) < .9 else np.array([1., 0, 0])
        self.beam(name, a, b, width, height or width, np.cross(side / np.linalg.norm(side), way))

    def lathe(self, name, u, v, rings, sides, flutes=0, start=0):
        """Turn a profile of (radius, z) about an upright axis. Flutes push every other corner in by this share."""
        t = start + np.arange(sides) * 2 * np.pi / sides
        k = np.where(np.arange(sides) % 2, 1 - flutes, 1)
        rows = [np.stack([u + r * k * np.cos(t), np.full(sides, z), -v - r * k * np.sin(t)], -1) for r, z in rings]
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
        shift = (ZERO - point) @ np.stack([ALONG, BACK], 1)
        for parts in self.tris.values():
            for k, t in enumerate(parts):
                u, v = t[..., 0] + shift[0], -t[..., 2] + shift[1]
                t = np.stack([u * ALONG[0] + v * BACK[0], t[..., 1] - LEVEL, -u * ALONG[1] - v * BACK[1]], -1).round(3)
                parts[k] = t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6]
        self.save(path)


def column(m, u, v, look, base, top, r, near=True, name=STONE):
    """An Ionic column. look has the ways that its scrolls face, "v" for north and south and "u" for east and west."""
    k = r / .66
    side = 14 if near else 8
    m.lathe(name, u, v, [(.96 * k, base), (.96 * k, base + .2 * k), (.84 * k, base + .33 * k), (.9 * k, base + .5 * k), (.72 * k, base + .64 * k)], side)
    head = top - 1.05 * k
    shaft = [(r, base + .64 * k), (.975 * r, base + .4 * (head - base)), (.85 * r, head)]
    m.lathe(name, u, v, shaft if near else shaft[::2], 40 if near else 24, .09)
    m.lathe(name, u, v, [(.86 * r, head), (.92 * r, head + .3 * k), (.78 * k, head + .62 * k)], side)
    for way in look:
        place = (lambda a, b: (u + a, v + b)) if way == "v" else (lambda a, b: (u + b, v - a))
        def roll(c, z, size, b0, b1, count):
            """A scroll, from its south or west end to the other one."""
            t = np.arange(count) * 2 * np.pi / count + np.pi / count
            one, two = (np.array([(*place(c + size * np.cos(q), b), z + size * np.sin(q)) for q in t])[:, [0, 2, 1]] * [1, 1, -1] for b in (b0, b1))
            a, d = np.roll(one, -1, 0), np.roll(two, -1, 0)
            m.add(name, np.concatenate([np.stack([one, d, a], 1), np.stack([one, two, d], 1)]))
            for p, back in ((one, False), (two, True)):
                fan = np.array([[p[0], p[i], p[i + 1]] for i in range(1, count - 1)])
                m.add(name, fan[:, ::-1] if back else fan)
        for q in (-1, 1):
            roll(q * .6 * k, head + .46 * k, .41 * k, -.64 * k, .64 * k, 10 if near else 8)
            if near:                                        # the middle of the scroll stands out
                roll(q * .6 * k, head + .46 * k, .2 * k, -.71 * k, .71 * k, 6)
        low, high = place(-.6 * k, -.58 * k), place(.6 * k, .58 * k)
        m.box(name, min(low[0], high[0]), min(low[1], high[1]), max(low[0], high[0]), max(low[1], high[1]), head + .5 * k, top - .16 * k, (0, 1))
    m.box(name, u - .7 * k, v - .7 * k, u + .7 * k, v + .7 * k, top - .16 * k, top, (1,))


def window(w, c, half, z0, z1, d=-.28, cols=3, rows=6, frame=True, hood=True, name=STONE, sill=True):
    """A sash window in a wall. frame puts a moulded surround on it, and hood a shelf on two brackets."""
    shape = s.box(c - half, z0, c + half, z1)
    w.reveal(WALL, shape, d)
    w.relief(GLASS, shape, d, d, "none")
    for k in range(1, cols):
        x = c - half + 2 * half * k / cols
        w.relief(SASH, s.box(x - .03, z0, x + .03, z1), d, d + .03, "none")
    for k in range(rows + 1):
        z = z0 + (z1 - z0) * k / rows
        t = .07 if k in (0, rows) else .05 if 2 * k == rows else .03
        w.relief(SASH, s.box(c - half, max(z0, z - t), c + half, min(z1, z + t)), d, d + .04, "none")
    if frame:
        out = shape.buffer(.36, join_style="mitre").intersection(s.box(c - 9, z0, c + 9, z1 + 9))
        w.relief(name, out.difference(shape), 0, .1)
    if sill:
        w.box(name, c - half - .5, c + half + .5, z0 - .16, z0, 0, .2, (4,))
    if hood:
        w.box(name, c - half - .52, c + half + .52, z1 + .72, z1 + .98, 0, .42, (4,))
        w.box(name, c - half - .4, c + half + .4, z1 + .36, z1 + .72, 0, .13, (4,))
        for q in (-1, 1):
            w.box(name, c + q * (half + .4) - .1, c + q * (half + .4) + .1, z1 + .2, z1 + .72, 0, .3, (4,))


def light(m, u0, v0, u1, v1, z, curb, ridge, hip=True, glass=GLASS, frame=SASH):
    """A roof light: a low box with a glass roof, whose ridge runs along the longer side."""
    m.sides(frame, s.box(u0, v0, u1, v1), z, curb)
    pitch(m, glass, u0, v0, u1, v1, curb, ridge, hip, frame)


def pitch(m, name, u0, v0, u1, v1, eave, ridge, hip=True, ends=None):
    """A roof with two or four slopes."""
    long = u1 - u0 >= v1 - v0
    point = (lambda a, b, z: (a, b, z)) if long else (lambda a, b, z: (b, a, z))
    a0, a1, b0, b1 = (u0, u1, v0, v1) if long else (v0, v1, u0, u1)
    half = (b1 - b0) / 2
    cut = min(half, (a1 - a0) / 2) if hip else 0
    r0, r1 = point(a0 + cut, b0 + half, ridge), point(a1 - cut, b0 + half, ridge)
    way = lambda a, b: (*(point(a, b, 0)[:2]), 0 if (a and not hip) else 1)
    m.face(name, [point(a0, b0, eave), point(a1, b0, eave), r1, r0], way(0, -1))
    m.face(name, [point(a0, b1, eave), point(a1, b1, eave), r1, r0], way(0, 1))
    m.face(name if hip else ends or name, [point(a0, b0, eave), point(a0, b1, eave), r0], way(-1, 0))
    m.face(name if hip else ends or name, [point(a1, b0, eave), point(a1, b1, eave), r1], way(1, 0))
