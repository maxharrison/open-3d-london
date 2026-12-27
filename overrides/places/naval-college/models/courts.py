"""The parts that the two domed courts share: dome, colonnade, pavilions and wings.
Plans are in metres in one local grid for both courts. u runs across from the middle of the walk towards a court, v runs north.
King William Court is Queen Mary Court mirrored in u, except for the ends, the backs and the roofs.
y = 0 is the floor of the colonnade, 7.45 m above sea level. Roofs, parapets and chimneys have the heights of the 1 m LiDAR survey."""
import numpy as np
import shapely as s
from shapely.affinity import rotate, translate

from kit import Front, Model

TURN = np.radians(29.9)
MIDDLE = np.array([538593.29, 177904.83])       # halfway between the domes
DOME = (28.1, 0)
DEEP = -4                                       # the walls end here, below the lowest ground
FLOOR, CAP, EAVES, RAIL = .05, 6.85, 8.3, 9.65  # colonnade: floor, column top, cornice top, balustrade top
SILL, TOP, APEX = 11.4, 16.0, 19.3              # wings: upper sill, cornice top, pediment top
PARAPET, BALUSTRADE = 16.9, 17.85               # wings: tops of a plain parapet and of a balustrade
MATERIALS = {
    "stone": (0xD6CFC0, 0, .86), "stone:aged": (0xB4AA94, 0, .92), "lead": (0x767B81, 0, .75), "glass": (0x39444C, 0, .15),
    "sash": (0xE2DCC4, 0, .7), "dark": (0x1D1E20, 0, .8), "gold": (0xE0A51E, .6, .35), "brick": (0x4B3C33, 0, .95)}
AGED = "stone:aged"
PITCH = 3.85                                    # one bay of the colonnade
SIDE = [1.925 - PITCH * k for k in range(-3, 25)]   # middles of the column pairs on the walk
ROOF = s.Polygon([(17.5, 14.5), (38.8, 14.5), (38.8, 10), (21.9, 10), (21.9, -10.2), (24.4, -10.2), (24.4, -20.7), (27, -20.7), (27, -27.4),
                  (28.3, -27.4), (28.3, -49.6), (27, -49.6), (27, -56.2), (24.4, -56.2), (24.4, -66.7), (22.1, -66.7), (22.1, -86.8),
                  (39.3, -86.8), (39.3, -91.4), (17.5, -91.4)])
OCTAGON = s.Polygon([(DOME[0] + a, b) for a, b in ((4.6, 6), (6, 4.6), (6, -4.6), (4.6, -6), (-4.6, -6), (-6, -4.6), (-6, 4.6), (-4.6, 6))])


def around(shape, step=90):
    """The same shape turned about the dome's axis."""
    return [rotate(shape, a, origin=DOME) for a in range(0, 360, step)]


def corners(points):
    return s.union_all(around(s.Polygon([(DOME[0] + a, b) for a, b in points])))


def disc(r, n=6):
    return s.Point(DOME).buffer(r, quad_segs=n)


def rail(centres, end):
    """Solid panels between the balusters above each window."""
    marks = [0] + [k for c in centres for k in (c - 1.15, c + 1.15)] + [end]
    return list(zip(marks[::2], marks[1::2]))


class Face(Front):
    def sweep(self, name, profile, s0, s1, ends=True):
        """Like the shared one, but with end faces that point outwards."""
        super().sweep(name, profile, s0, s1, False)
        along = np.array([self.along[0], 0, -self.along[1]])
        for q, out in ((s0, -along), (s1, along)) if ends else ():
            for x in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(profile).buffer(0))):
                v = np.array([self.at(q, h, d) for d, h in x.exterior.coords[:3]])
                self.m.add(name, v if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), out) > 0 else v[::-1])


class Court(Model):
    def __init__(self, sign, point):
        super().__init__(MATERIALS)
        self.sign, self.point = sign, np.asarray(point, float)

    # Placing
    def p(self, q):
        u, v = q[0] * self.sign, q[1]
        c, d = np.cos(TURN), np.sin(TURN)
        return MIDDLE + (u * c - v * d, u * d + v * c) - self.point

    def x(self, u, v, y):
        e = self.p((u, v))
        return np.array([e[0], y, -e[1]])

    def front(self, a, b, inside):
        return Face(self, self.p(a), self.p(b), self.p(inside))

    # Solids
    def flat(self, name, shape, y, up=True):
        for q in s.get_parts(shape):
            if q.geom_type != "Polygon" or q.area < 1e-4:
                continue
            for t in s.get_parts(s.constrained_delaunay_triangles(q)):
                v = np.array([self.x(a, b, y) for a, b in t.exterior.coords[:3]])
                self.add(name, v if (np.cross(v[1] - v[0], v[2] - v[0])[1] > 0) == up else v[::-1])

    def sides(self, name, shape, y0, y1):
        for q in s.get_parts(shape):
            if q.geom_type != "Polygon" or q.area < 1e-4:
                continue
            q = s.geometry.polygon.orient(q, self.sign)
            for ring in (q.exterior, *q.interiors):
                for a, b in zip(ring.coords, ring.coords[1:]):
                    A, B, C, D = self.x(*a, y0), self.x(*b, y0), self.x(*b, y1), self.x(*a, y1)
                    self.add(name, [[A, B, C], [A, C, D]])

    def solid(self, name, shape, y0, y1, top=None, under=False):
        self.sides(name, shape, y0, y1)
        self.flat(top or name, shape, y1)
        if under:
            self.flat(name, shape, y0, False)

    def box(self, name, u0, u1, v0, v1, y0, y1, top=None, under=False):
        self.solid(name, s.box(min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1)), y0, y1, top, under)

    def mould(self, name, shape, tiers, cut=None, top=None):
        """Bands that run round a plan. tiers lists (how far out, y0, y1) from the bottom up."""
        grown = [shape.buffer(g, join_style="mitre") for g, _, _ in tiers]
        inner = shape.buffer(-.3, join_style="mitre")
        keep = [(g if cut is None else g.difference(cut)) for g in grown]
        for i, (_, y0, y1) in enumerate(tiers):
            self.sides(name, keep[i].difference(inner), y0, y1)
            below = shape if i == 0 else grown[i - 1]
            self.flat(name, keep[i].difference(below), y0, False)
            above = grown[i + 1] if i + 1 < len(tiers) else inner
            self.flat(top or name if i + 1 == len(tiers) else name, keep[i].difference(above), y1)

    def skin(self, name, rows):
        """A closed surface through rings of points about the dome's axis, from the bottom up."""
        for a, b in zip(rows, rows[1:]):
            a2, b2 = np.roll(a, -1, 0), np.roll(b, -1, 0)
            t = np.concatenate([np.stack([a, a2, b2], 1), np.stack([a, b2, b], 1)])
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            t = t[np.linalg.norm(n, axis=1) > 1e-6]
            self.add(name, t if self.sign > 0 else t[:, ::-1])

    def turned(self, name, centre, rings, sides, start=0.):
        """A lathe shape: rings of (radius, y)."""
        t = start + np.arange(sides) * 2 * np.pi / sides
        self.skin(name, [np.array([self.x(centre[0] + r * np.cos(a), centre[1] + r * np.sin(a), y) for a in t]) for r, y in rings])

    def quad(self, name, a, b, c, d, out):
        """Four (u, v, y) corners, facing the same way as out."""
        q = [self.x(*k) for k in (a, b, c, d)]
        o = self.x(*(np.asarray(a) + out)) - q[0]
        t = [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
        self.add(name, [k if np.dot(np.cross(np.subtract(k[1], k[0]), np.subtract(k[2], k[0])), o) > 0 else k[::-1] for k in t
                        if np.linalg.norm(np.cross(np.subtract(k[1], k[0]), np.subtract(k[2], k[0]))) > 1e-6])

    # Walls
    def wall(self, F, name, s0, s1, h0, h1, holes=(), d=0):
        F.relief(name, s.box(s0, h0, s1, h1).difference(s.union_all(list(holes))) if len(holes) else s.box(s0, h0, s1, h1), d, d, "none")

    def head(self, c, w, h0, h1, head=0, steps=6):
        """An opening. head is 0 for a flat top, 1 for a round one, or the rise of a shallow curve."""
        if head == 1:
            t = np.linspace(0, np.pi, steps + 1)
            return s.Polygon([(c - w / 2, h0), (c + w / 2, h0), *zip(c + w / 2 * np.cos(t), h1 - w / 2 + w / 2 * np.sin(t))])
        if head:
            t = np.linspace(1, -1, 4)
            return s.Polygon([(c - w / 2, h0), (c + w / 2, h0), *zip(c + w / 2 * t, h1 - head * t ** 2)])
        return s.box(c - w / 2, h0, c + w / 2, h1)

    def window(self, F, c, w, h0, h1, head=0, bars=(3, 4), wood="sash", trim=0., depth=.3, stone="stone", out=.09, fill="glass", d=0, steps=6):
        shape = self.head(c, w, h0, h1, head, steps)
        F.reveal(stone, shape, d - depth, d)
        F.relief(fill, shape, d - depth, d - depth, "none")
        n, m = bars
        for k in range(1, n):
            F.relief(wood, s.box(c - w / 2 + w * k / n - .025, h0, c - w / 2 + w * k / n + .025, h1).intersection(shape), d - depth + .03, d - depth + .03, "none")
        for k in range(1, m):
            q = h0 + (h1 - h0) * k / m
            F.relief(wood, s.box(c - w / 2, q - .025, c + w / 2, q + .025).intersection(shape), d - depth + .03, d - depth + .03, "none")
        if trim:
            ring = shape.buffer(trim, join_style="mitre").difference(shape)
            band = s.box(c - 9, h0, c + 9, h1 + 9)
            F.relief(stone, ring.intersection(band), d + out, d + out, "none")
            F.relief(stone, shape.buffer(trim, join_style="mitre").intersection(band), d, d + out, face=False)
        return shape

    def band(self, F, name, outer, inner, out):
        """A flat moulding round an opening: its face and its outer edge."""
        F.relief(name, outer.difference(inner), out, out, "none")
        F.relief(name, outer, 0, out, face=False)

    def niche(self, F, c, w, h0, h1, framed=False):
        """A round-headed recess with an archivolt on two imposts."""
        shape = self.head(c, w, h0, h1, 1, 4)
        F.reveal("stone", shape, -.45)
        F.relief(AGED, shape, -.45, -.45, "none")
        spring = h1 - w / 2
        self.band(F, "stone", self.head(c, w + .4, spring - .05, h1 + .2, 1, 4), self.head(c, w, spring - 1, h1, 1, 4), .08)
        F.box("stone", c - w / 2 - .25, c - w / 2, spring - .16, spring, 0, .12, (4,))
        F.box("stone", c + w / 2, c + w / 2 + .25, spring - .16, spring, 0, .12, (4,))
        if framed:
            outer = s.box(c - w / 2 - .5, h0, c + w / 2 + .5, h1 + .55)
            F.relief("stone", outer.difference(s.box(c - w / 2 - .32, h0 - 1, c + w / 2 + .32, h1 + .37)), 0, .12)
        return shape

    def pediment(self, F, c, half, y=TOP, rise=APEX - TOP, hole=None, back=6., inner="stone", arc=False, out=.55, thick=.5):
        """A gable: the panel, the sloping cornice and the lead roof that runs back from it."""
        f = np.linspace(-1, 1, 13 if arc else 3)
        lift = (np.sqrt((1.25 ** 2) - f ** 2) - .75) / .5 if arc else 1 - abs(f)
        line = [(c + half * a, y + rise * b) for a, b in zip(f, lift)]
        panel = s.Polygon([*line, line[0]])
        F.relief(inner, panel if hole is None else panel.difference(hole), 0, 0, "none")
        low = s.Polygon([*line, *[(a, b - thick) for a, b in line[::-1]]]).intersection(panel)
        F.relief("stone", low, 0, out)
        for a, b in zip(line, line[1:]):
            A, B, C, D = (F.at(p, h + .04, d) for (p, h), d in ((a, out + .03), (b, out + .03), (b, -back), (a, -back)))
            t = [[A, B, C], [A, C, D]]
            self.add("lead", [k if np.cross(k[1] - k[0], k[2] - k[0])[1] > 0 else k[::-1] for k in t])

    def order(self, F, spans, h0, h1, d=.16, name="stone"):
        """Flat pilasters with a base and a capital."""
        for a, b in spans:
            F.box(name, a, b, h0, h1, 0, d, (0, 1, 4))
            F.box(name, a - .08, b + .08, h1 - .22, h1, 0, d + .1, (1, 4))

    def quoins(self, F, s0, s1, h0, h1, d=.1, step=.8, name="stone", tooth=0):
        n = max(1, round((h1 - h0) / step))
        k = (h1 - h0) / n
        for i in range(n):
            a, b = (s0, s1 - tooth) if tooth > 0 and i % 2 else (s0 - tooth, s1) if i % 2 else (s0, s1)
            F.box(name, a, b, h0 + i * k + .03, h0 + (i + 1) * k - .03, 0, d, (1, 4))

    def balusters(self, F, s0, s1, h0, h1, d, pitch=.42, r=.12, plain=False):
        n = max(1, round((s1 - s0) / pitch))
        for k in range(n):
            q = s0 + (k + .5) * (s1 - s0) / n
            if plain:
                F.box("stone", q - .07, q + .07, h0, h1, d - .07, d + .07, (0, 1))
            else:
                F.lathe("stone", q, d, [(r * .7, h0), (r, h0 + .35 * (h1 - h0)), (r * .6, h1)], 3)

    def rail(self, F, solids, h0, h1, d=0, half=.2, pitch=.42, plain=False):
        """A parapet: solid panels at solids, balusters between them, under one coping."""
        a, b = solids[0][0], solids[-1][1]
        t = h1 - h0
        F.box("stone", a, b, h0, h0 + .26 * t, d - half, d + half, (0,))
        F.box("stone", a, b, h1 - .16 * t, h1, d - half - .04, d + half + .04)
        for i, (p, q) in enumerate(solids):
            F.box("stone", p, q, h0 + .26 * t, h1 - .16 * t, d - half + .02, d + half + .02, (0, 1))
            if i:
                self.balusters(F, solids[i - 1][1], p, h0 + .26 * t, h1 - .16 * t, d, pitch, plain=plain)

    # The dome
    def dome(self):
        c = DOME
        self.solid("stone", OCTAGON, TOP, 20.2, "lead")
        self.mould("stone", OCTAGON, [(.14, 20.2, 20.42), (.48, 20.42, 20.85)])
        self.flat("lead", OCTAGON, 20.8)
        core = corners([(3.3, 3.3), (3.75, 5.25), (4.55, 5.25), (5.25, 4.55), (5.25, 3.75)])
        cover = corners([(3.6, 3.6), (3.72, 5.85), (4.6, 5.85), (5.85, 4.6), (5.85, 3.72)])
        ring = disc(5.68).union(cover)
        # The masks under the cornice, as plain bosses
        for q in around(s.MultiPoint([(c[0] + 4.6, 6.0), (c[0] + 6.0, 4.6)])):
            for g in q.geoms:
                a = np.subtract(g.coords[0], c); a = np.add(c, a * 1.02)
                self.turned("stone", a, [(.05, 19.55), (.28, 19.85), (.28, 20.2)], 4)
        self.solid("stone", ring, 20.85, 21.12)
        # Drum wall with twelve tall windows
        slots, angles = [], [a + b for a in range(0, 360, 90) for b in (-24, 0, 24)]
        for a in angles:
            slots.append(rotate(s.box(c[0] + 4.55, -.47, c[0] + 6, .47), a, origin=c))
        self.solid("stone", disc(5.08).union(core).difference(s.union_all(slots)), 21.12, 25.75)
        for a in angles:
            pts = [np.array(q) for q in rotate(s.LineString([(c[0] + 4.72, -.5), (c[0] + 4.72, .5)]), a, origin=c).coords]
            n = np.append((pts[0] + pts[1]) / 2 - c, 0)
            self.quad("glass", (*pts[0], 21.12), (*pts[1], 21.12), (*pts[1], 25.75), (*pts[0], 25.75), n)
        shaft = lambda q, sides=6: (
            self.turned("stone", q, [(.33, 21.12), (.25, 21.4), (.215, 25.2), (.37, 25.75)], sides))
        for a in range(0, 360, 90):
            for b in (-32.5, -16.2, -8.2, 8.2, 16.2, 32.5):
                t = np.radians(a + b)
                shaft((c[0] + 5.36 * np.cos(t), 5.36 * np.sin(t)))
            for q in ((4.0, 5.5), (4.93, 4.93), (5.5, 4.0)):
                g = rotate(s.Point(c[0] + q[0], q[1]), a, origin=c)
                shaft((g.x, g.y))
            for b in (-39, 39):
                k = rotate(s.box(c[0] + 5, -.22, c[0] + 5.28, .22), a + b, origin=c)
                self.sides("stone", k, 21.12, 25.75)
        # Entablature and attic
        self.sides("stone", ring, 25.75, 26.45)
        self.flat("stone", ring, 25.75, False)
        self.mould("stone", ring, [(.2, 26.45, 26.65), (.56, 26.65, 27.0)])
        self.flat("lead", ring, 26.95)
        attic, holes = disc(5.3, 8), []
        for k in range(16):
            holes.append(rotate(s.box(c[0] + 4.9, -.33, c[0] + 6, .33), 22.5 * k, origin=c))
        self.sides("stone", attic, 27, 27.55)
        self.flat("stone", attic, 27.55)
        self.sides("stone", attic.difference(s.union_all(holes)), 27.55, 28.45)
        self.sides("dark", disc(4.98, 8), 27.55, 28.45)
        self.sides("stone", attic, 28.45, 29.1)
        self.flat("stone", attic, 28.45, False)
        for k in range(16):
            for b in (-15.2, -7.3):
                strip = rotate(s.box(c[0] + 5.2, -.23, c[0] + 5.46, .23), 22.5 * k + b, origin=c)
                self.sides("stone", strip, 27, 29.1)
        self.mould("stone", attic, [(.28, 29.1, 29.32)], top="lead")
        self.turned("lead", c, [(5.42, 29.32), (5.42, 29.72), (5.06, 29.84), (4.8, 30.42)], 24)
        # Ribbed lead: 32 raised rolls
        n, rows = 32, []
        base = np.arange(n) * 2 * np.pi / n + np.pi / n
        ang = np.stack([base - .035, base - .02, base + .02, base + .035], 1).reshape(-1)
        lift = np.tile([0, .13, .13, 0], n)
        curve = lambda t: (4.72 * np.cos(t), 30.42 + 5.25 * np.sin(t))
        for t in np.radians([0, 14, 28, 42, 56, 71]):
            r, y = curve(t)
            rows.append(np.array([self.x(c[0] + (r + k * np.cos(t)) * np.cos(a), (r + k * np.cos(t)) * np.sin(a), y + k * np.sin(t)) for a, k in zip(ang, lift)]))
        self.skin("lead", rows)
        for k in range(16):
            self.oval(22.5 * k, 31.75)
        for k in range(8):
            self.lucarne(45 * k, 34.75)
        # Lantern
        self.turned("lead", c, [(1.55, 35.3), (1.72, 35.5), (1.72, 35.75), (1.35, 35.95), (0.02, 35.95)], 12)
        self.turned("dark", c, [(.36, 35.95), (.36, 37.9)], 8)
        for k in range(8):
            q = rotate(s.box(c[0] + .6, -.14, c[0] + .93, .14), 45 * k + 22.5, origin=c)
            self.sides("stone", q, 35.95, 37.9)
            self.sides("stone", q.buffer(.06, join_style="mitre"), 37.62, 37.9)
        belt = s.Polygon([(c[0] + 1.04 * np.cos(a), 1.04 * np.sin(a)) for a in np.arange(8) * np.pi / 4 + np.pi / 8])
        self.solid("stone", belt, 37.9, 38.4, under=True)
        self.mould("stone", belt, [(.2, 38.4, 38.7)])
        self.flat("stone", belt, 38.68)
        self.turned("gold", c, [(.78, 38.68), (.72, 39.12), (.56, 39.16), (.66, 39.4), (.62, 39.6), (.32, 39.85), (.22, 40.2), (.13, 40.3),
                                (.29, 40.48), (.33, 40.7), (.24, 40.92), (.09, 41.05), (.07, 42.7), (.17, 42.8), (.02, 43.0)], 10)
        flag = lambda pts, h: self.plate("gold", pts, h)
        flag([(-.05, 41.65), (-1.25, 41.6), (-1.0, 41.92), (-1.3, 42.3), (-.05, 42.25)], .06)
        flag([(.05, 41.86), (1.05, 41.9), (1.05, 41.76), (1.3, 41.96), (1.05, 42.16), (1.05, 42.02), (.05, 42.06)], .06)
        flag([(.05, 41.6), (.12, 41.6), (.7, 41.9), (.7, 42.0), (.12, 42.3), (.05, 42.3), (.5, 41.95)], .05)

    def plate(self, name, pts, half):
        """A flat upright plate through the axis, along the walk's cross direction."""
        F = self.front((DOME[0], half), (DOME[0] + 1, half), (DOME[0], -1))
        F.relief(name, s.Polygon(pts), -2 * half, 0)
        G = self.front((DOME[0], -half), (DOME[0] + 1, -half), (DOME[0], 1))
        G.relief(name, s.Polygon(pts), 0, 0, "none")

    def lucarne(self, a, y):
        """A small round window that stands up from the lead near the lantern."""
        d = 4.72 * np.cos(np.arcsin((y - .4 - 30.42) / 5.25)) + .1
        q = [rotate(s.Point(DOME[0] + d, b), a, origin=DOME) for b in (0, 1)]
        F = self.front((q[0].x, q[0].y), (q[1].x, q[1].y), DOME)
        ring = lambda k: s.Polygon([((.24 + k) * np.cos(b), y + (.3 + k) * np.sin(b)) for b in np.arange(6) * np.pi / 3 + np.pi / 6])
        F.relief("lead", ring(.13), -1.3, 0, face=False)
        F.relief("lead", ring(.13).difference(ring(0)), 0, 0, "none")
        F.relief("dark", ring(0), -.02, -.02, "none")

    def oval(self, a, y, n=8):
        """An oval window that lies in the curve of the lead, with a raised rim."""
        t, a = np.arcsin((y - 30.42) / 5.25), np.radians(a)
        out = np.array([np.cos(t) / 4.72, np.sin(t) / 5.25]); out /= np.linalg.norm(out)
        at = lambda side, up, d: ((4.72 * np.cos(t) + out[0] * d - out[1] * up), side, y + out[1] * d + out[0] * up)
        place = lambda r, side, h: self.x(DOME[0] + r * np.cos(a) - side * np.sin(a), r * np.sin(a) + side * np.cos(a), h)
        ring = lambda w, h, d: np.array([place(*at(w * np.cos(b), h * np.sin(b), d)) for b in np.arange(n) * 2 * np.pi / n + np.pi / n])
        self.skin("lead", [ring(.45, .64, -.12), ring(.45, .64, .2), ring(.32, .5, .2)])
        c = ring(.33, .51, .17)
        fan = np.array([[c[0], c[k], c[k + 1]] for k in range(1, n - 1)])
        self.add("dark", fan if self.sign > 0 else fan[:, ::-1])

    def clock(self, north):
        c, y = DOME, 28.62
        d = 5.62
        F = self.front((c[0] - 5, d if north else -d), (c[0] + 5, d if north else -d), c)
        body = s.Point(5, 28.35).buffer(1.75, quad_segs=6).intersection(s.box(0, 28.35, 10, 40)).union(s.box(3.6, 27, 6.4, 28.35))
        F.relief("stone", body, -1.1, 0)
        F.relief("stone", s.Point(5, 28.35).buffer(1.85, quad_segs=6).difference(s.Point(5, 28.35).buffer(1.5, quad_segs=6)).intersection(s.box(0, 28.35, 10, 40)), -.9, .2)
        F.relief("dark", s.Point(5, y).buffer(1.12, quad_segs=5), 0, .06)
        ring = s.Point(5, y).buffer(1.12, quad_segs=5).difference(s.Point(5, y).buffer(1.02, quad_segs=5))
        F.relief("gold", ring, .06, .1, "none")
        for k in range(12):
            F.relief("gold", rotate(s.box(4.93, y + .66, 5.07, y + .94), 30 * k, origin=(5, y)), .09, .09, "none")
        F.relief("gold", rotate(s.box(4.95, y, 5.05, y + .86), -150, origin=(5, y)), .1, .1, "none")
        F.relief("gold", rotate(s.box(4.93, y, 5.07, y + .55), 60, origin=(5, y)), .1, .1, "none")

    # The colonnade
    def column(self, u, v):
        self.turned("stone", (u, v), [(.45, .72), (.46, .85), (.345, .93), (.285, 6.48), (.42, 6.68)], 8, np.pi / 8)
        cap = s.box(u - .46, v - .46, u + .46, v + .46)
        self.sides("stone", cap, 6.68, CAP)
        self.flat("stone", cap, 6.68, False)

    def colonnade(self):
        u, north, south, half = 17.87, 14.1, -91.03, 1.02
        wide = [28.0 + 3.84 * k for k in (-1.5, -.5, .5, 1.5)]
        pairs = [(u, v + d) for v in SIDE[1:-1] for d in (-.52, .52)] + [(a + d, v) for v in (north, south) for a in wide for d in (-.52, .52)]
        far = 38.17
        # A mapped path crosses at v = -89.5, so the south corner has no column on the walk side.
        ends = [(u, north - 1.05), (u + 1.05, north), (u + 1.05, south), (far - 1.05, north), (far - 1.05 + .4, south)]
        for q in pairs + ends:
            self.column(*q)
        lower = DEEP
        for v in SIDE[1:-1]:
            self.box("stone", u - .52, u + .52, v - half, v + half, -.5, .72)
        for v in (north, south):
            for a in wide:
                self.box("stone", a - half, a + half, v - .52, v + .52, -.5, .72)
            piers = [(u, north, 1, -1), (u, south, 1, 0), (far, north, -1, 0), (far + .4, south, -1, 0)]
        for a, b, du, dv in piers:
            foot = s.box(a - .57, b - .57, a + .57, b + .57)
            foot = foot.union(translate(foot, du * 1.05, 0)).union(translate(foot, 0, dv * 1.05) if dv else foot)
            self.solid("stone", foot, -.5, .72)
            self.box("stone", a - .5, a + .5, b - .5, b + .5, .72, CAP)
            self.box("stone", a - .57, a + .57, b - .57, b + .57, .72, 1.0)
            self.box("stone", a - .6, a + .6, b - .6, b + .6, CAP - .25, CAP, under=True)
        for a, b, w in ((far, 10.2, .25), (far + .4, -87.0, -.25)):      # the pilasters where the ends meet the wings
            self.box("stone", a - .5, a + .5, b, b + 2 * w, 0, CAP)
        # Floor, and the basement under the north end
        floor = ROOF.buffer(.2, join_style="mitre")
        self.solid(AGED, floor, lower, FLOOR)
        self.box("stone", 17.02, 17.4, -91.88, 14.98, lower, 0)
        self.box("stone", 17.02, 39.02, 14.6, 14.98, lower, 0)
        # Low balustrades between the pedestals. The bays that people walk through stay open.
        F = self.front((u, 0), (u, -10), (30, -5))
        for a, b in zip(SIDE, SIDE[1:]):
            m = (a + b) / 2
            if min(abs(m), abs(m + 38.5), abs(m + 88.5)) > 1:
                self.low(F, -a + half, -b - half)
        for v, n in ((north, 1), (south, -1)):
            F = self.front((0, v), (10, v), (5, v - 5 * n))
            marks = [18.92 + .5] + [k for a in wide for k in (a - half, a + half)] + [far - 1.55]
            for a, b in zip(marks[::2], marks[1::2]):
                self.low(F, a, b)
        # Entablature, ceiling and roof
        beam = ROOF.difference(ROOF.buffer(-.75, join_style="mitre"))
        self.sides("stone", beam, CAP, 7.7)
        self.flat("stone", beam, CAP, False)
        self.flat("sash", ROOF, 7.25, False)
        self.mould("stone", ROOF, [(.14, 7.7, 7.85), (.58, 7.85, EAVES)])
        self.flat("lead", ROOF, EAVES - .02)
        self.leads()
        for v in SIDE:
            self.rib(18.2, 21.9, v - .5, v + .5)
        for a in wide:
            self.rib(a - .5, a + .5, 10.1, 13.8)
            self.rib(a - .5, a + .5, -86.9, -90.7)
        self.rib(19.2, 19.5, -86, 10); self.rib(20.9, 21.2, -86, 10)
        # Balustrade on the roof
        F = self.front((17.55, 14.5), (17.55, -91.4), (30, 0))
        at = lambda v: 14.5 - v
        self.rail(F, [(-.05, at(SIDE[1] + 2.83))] + [(at(v + half), at(v - half)) for v in SIDE[1:-1]] + [(at(SIDE[-2] - 2.83), 105.95)], EAVES, RAIL, -.2)
        for v, n, e in ((14.45, 1, 38.8), (-91.35, -1, 39.3)):
            F = self.front((17.5, v), (e, v), (20, v - 5 * n))
            self.rail(F, [(.35, wide[0] - 2.83 - 17.5)] + [(a - half - 17.5, a + half - 17.5) for a in wide] + [(wide[-1] + 2.83 - 17.5, e - 17.5)], EAVES, RAIL, -.2)
            F = self.front((e, v), (e, 10 if n > 0 else -86.8), (20, v))
            length = 4.4
            self.rail(F, [(.2, 1.1), (length - .9, length)], EAVES, RAIL, -.2)

    def leads(self):
        """The lead roof behind the balustrade. On King William Court its middle rises towards the courtyard."""
        inner = ROOF.buffer(-.75, join_style="mitre")
        for v0, v1, y in ((-92, -57, 8.95), (-57, 15, 9.35)) if self.sign < 0 else ((-92, -50, 8.75), (-50, -27, 9.05), (-27, 15, 8.75)):
            self.solid("lead", inner.intersection(s.box(0, v0, 99, v1)), EAVES - .1, y)
        if self.sign < 0:
            v0, v1 = -54.2, -23.5
            self.box("lead", 22.3, 26.3, v0, v1, 9.3, 10.45)
            slope = [(18.6, v0, 9.4), (22.3, v0, 10.45), (22.3, v1, 10.45), (18.6, v1, 9.4)]
            self.hexa("lead", [self.x(u, v, 9.3) for u, v, _ in slope] + [self.x(*q) for q in slope])

    def low(self, F, a, b):
        F.box("stone", a, b, .6, .74, -.24, .24, (3, 5))
        self.balusters(F, a, b, 0, .6, 0, .9, plain=True)

    def rib(self, u0, u1, v0, v1):
        shape = s.box(min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1))
        self.sides("sash", shape, 7.05, 7.25)
        self.flat("sash", shape, 7.05, False)

    def backs(self, brick):
        """The side of the walk that faces the courtyard: piers, two solid parts with turrets and a deep middle with a gable."""
        for v in (-13.45, -17.3, -59.65, -63.5):
            for d in (-.5, .5):
                a, b = v + d - .42, v + d + .42
                self.box(AGED, 22.3, 24.3, a + .05, b - .05, 0, CAP + .4)
                self.box(AGED, 22.2, 24.4, a, b, 0, .8)
                self.box(AGED, 22.2, 24.4, a, b, 6.45, CAP, under=True)
                for k in range(4):
                    self.box(AGED, 22.22, 24.38, a - .02, b + .02, .9 + k * 1.4, 2.18 + k * 1.4)
        for a, b in ((-20.7, -27.4), (-56.2, -49.6)):
            self.box(AGED, 21.95, 26.6, a, b, 0, 7.4)
            F = self.front((21.95, a), (21.95, b), (25, (a + b) / 2))
            for c in ((1.0, 2.9), (3.8, 5.7)):
                for q in (c[0], c[1] - .8):
                    self.quoins(F, q, q + .8, .8, 6.4, .14, .93, AGED)
                    F.box(AGED, q - .1, q + .9, 0, .8, 0, .28, (4,))
                    F.box(AGED, q - .1, q + .9, 6.4, CAP, 0, .28, (4,))
            if a > -30 or self.sign < 0:                # Queen Mary Court has only the northern one (photos 13 and 26)
                self.turret(24.6, (a + b) / 2)
            G = self.front((27.0, a), (27.0, b), (25, (a + b) / 2))
            self.wall(G, "stone", 0, 6.7 if a > -30 else 6.6, 0, 7.5, [self.window(G, 3.3, 1.5, 1.2, 5.2, 1, (3, 5), trim=.25)], .02)
        self.box(AGED, 27.6, 27.9, -49.6, -27.4, 0, 7.4)
        F = self.front((27.6, -27.4), (27.6, -49.6), (30, -40))
        self.order(F, [(c - .45, c + .45) for c in (1.6, 5.3, 8.6, 13.6, 16.9, 20.6)], 0, CAP, .22, AGED)
        F.relief("dark", self.head(11.1, 2, 0, 4.6, 1), .02, .02, "none")
        F.relief(AGED, self.head(11.1, 2.7, 0, 4.95, 1).difference(self.head(11.1, 2, -1, 4.6, 1)), 0, .15)
        for c in (3.45, 6.95, 15.25, 18.75):
            self.band(F, AGED, self.head(c, 1.9, 1.2, 5.4, 1, 6), self.head(c, 1.5, 1.2, 5.2, 1, 6), .1)
        G = self.front((28.3, -27.4), (28.3, -49.6), (20, -40))
        holes = [self.window(G, c, 1.6, 1.4, 5.6, 1, (3, 5), trim=.25) for c in (3.4, 7.0, 15.2, 18.8)] + [self.window(G, 11.1, 2, 0, 4.8, 1, (1, 1), trim=.4, fill="dark")]
        self.wall(G, brick, 0, 22.2, 0, 7.6, holes, .02)
        self.order(G, [(c - .4, c + .4) for c in (.5, 5.2, 8.9, 13.3, 17.0, 21.7)], 0, 6.8, .2)
        # The gable over the middle
        G = self.front((28.35, -27.4), (28.35, -49.6), (20, -40))
        self.pediment(G, 11.1, 9.4, EAVES, 3.6, back=2)
        H = self.front((26.35, -27.4), (26.35, -49.6), (30, -40))
        H.relief("stone", s.Polygon([(1.7, EAVES), (20.5, EAVES), (11.1, EAVES + 3.6)]), 0, 0, "none")
        self.box("stone", 27.0, 28.2, -39.1, -37.9, EAVES + 3, EAVES + 4)

    def turret(self, u, v):
        """The square open lanterns that stand on the colonnade roof."""
        c = (u, v)
        self.box("stone", u - 1.45, u + 1.45, v - 1.45, v + 1.45, EAVES, 9.7)
        for q in ((1.35, 0), (-1.35, 0), (0, 1.35), (0, -1.35)):
            a, b = (u + q[0] + q[1], v + q[1] - q[0]), (u + q[0] - q[1], v + q[1] + q[0])
            F = self.front(a, b, c)
            hole = self.head(1.35, .95, 9.7, 11.75, 1, 6)
            F.relief("stone", s.box(0, 9.7, 2.7, 12.35).difference(hole), -.4, 0, "holes")
            G = self.front(np.add(a, np.multiply(q, -.3)), np.add(b, np.multiply(q, -.3)), (u + 2 * q[0], v + 2 * q[1]))
            G.relief("stone", s.box(.4, 9.7, 2.3, 12.35).difference(hole), 0, 0, "none")      # the inner side
            for k in (0, 2.25):
                F.box("stone", k, k + .45, 9.7, 12.35, 0, .1, (0, 1, 4))
        square = s.box(u - 1.35, v - 1.35, u + 1.35, v + 1.35)
        self.flat("stone", square, 12.35, False)
        self.mould("stone", square, [(.15, 12.35, 12.5), (.38, 12.5, 12.75)])
        self.turned("stone", c, [(1.75, 12.75), (1.75, 13.1), (1.95, 13.12), (1.95, 13.22), (1.2, 13.55), (.65, 14.1), (.45, 14.6), (.6, 14.65), (.6, 14.78), (.12, 14.8)], 4, np.pi / 4)
        self.turned("stone", c, [(.12, 14.8), (.32, 14.98), (.38, 15.18), (.27, 15.4), (.03, 15.55)], 6)

    # The pavilions at the ends of the walk
    def arch_window(self, F, c, deep, base=SILL):
        """The tall window that breaks through the cornice."""
        shape = self.head(c, 2.6, base, 17.45, 1, 10)
        F.reveal("stone", shape, -deep)
        F.relief("glass", shape, -deep, -deep, "none")
        for k in range(1, 5):
            F.relief("lead", s.box(c - 1.3 + 2.6 * k / 5 - .02, base, c - 1.3 + 2.6 * k / 5 + .02, 17.45).intersection(shape), .03 - deep, .03 - deep, "none")
        for h in np.arange(base + .75, 17.3, .78):
            F.relief("lead", s.box(c - 1.3, h - .02, c + 1.3, h + .02).intersection(shape), .03 - deep, .03 - deep, "none")
        self.band(F, "stone", self.head(c, 3.3, TOP, 17.8, 1, 10), self.head(c, 2.6, TOP - 1, 17.45, 1, 10), .1)
        return shape

    def oval_window(self, F, c, low=11.8, high=14.9):
        """A sash window between two small columns, under an arch with an oval light."""
        arch = self.head(c, 3.0, 14.6, 18.05, 1, 10)
        light = s.Polygon([(c + .72 * np.cos(a), 16.95 + .52 * np.sin(a)) for a in np.arange(8) * np.pi / 4 + np.pi / 8])
        F.reveal("stone", arch.intersection(s.box(c - 3, TOP, c + 3, 20)), -.4)
        F.relief("stone", arch.difference(light), -.4, -.4, "none")
        F.reveal("stone", light, -.6, -.4)
        F.relief("glass", light, -.6, -.6, "none")
        for a in (0, 60, 120):
            F.relief("sash", rotate(s.box(c - .8, 16.92, c + .8, 16.98), a, origin=(c, 16.95)).intersection(light), -.57, -.57, "none")
        recess = s.box(c - 1.5, SILL, c + 1.5, 15.2)
        F.reveal("stone", recess, -.4)
        w = self.window(F, c, 1.7, low, high, 0, (4, 6), trim=0, d=-.4, depth=.2)
        self.wall(F, "stone", c - 1.5, c + 1.5, SILL, 15.2, [w], -.4)
        for k in (-1.2, 1.2):
            F.box("stone", c + k - .16, c + k + .16, SILL, 15.2, -.4, -.1, (0, 1, 4))
        return arch.intersection(s.box(c - 3, TOP, c + 3, 20)), recess

    def pavilion(self, u0, u1, v0, v1, faces):
        """The raised corner block. faces lists the sides to dress, with their kind of window."""
        shape = s.box(u0, v0, u1, v1)
        cuts = []
        for side, kind in faces.items():
            a, b, inside = {"walk": ((u0, v1), (u0, v0), (u0 + 5, (v0 + v1) / 2)), "north": ((u0, v1), (u1, v1), (u0 + 5, v1 - 5)),
                            "south": ((u0, v0), (u1, v0), (u0 + 5, v0 + 5)), "back": ((u1, v1), (u1, v0), (u1 - 5, (v0 + v1) / 2))}[side]
            F = self.front(a, b, inside)
            n, c = F.length, F.length / 2
            half = 6.5 if n > 15 else c + .35
            holes, over = [], None
            if kind == "arch":
                over = self.arch_window(F, c, .16 if side == "walk" else .5)      # the octagon stands just behind the walk side
                holes = [over]
                cut = 1.4
            elif kind == "oval":
                over, recess = self.oval_window(F, c)
                holes, cut = [recess], 1.55
            if side == "walk":
                self.order(F, [(c + q * k - .33, c + q * k + .33) for q in (-1, 1) for k in (1.85, 2.6, 5.5, 6.35, 9.5)], SILL, 15.3)
                for q in (-1, 1):
                    if kind == "arch":
                        holes.append(self.niche(F, c + q * 4.05, 1.25, 11.65, 14.35, True))
                    else:
                        holes.append(self.window(F, c + q * 4.05, 1.35, 11.8, 14.6, 1, (3, 6), trim=.25))
                    holes.append(self.niche(F, c + q * 7.92, 1.25, 11.65, 14.6))
            elif n < 15 and kind in ("arch", "oval") and side != self.plain:
                self.order(F, [(c + q * k - .35, c + q * k + .35) for q in (-1, 1) for k in ((1.85, 2.6, 5.75) if kind == "arch" else (2.05, 2.8, 5.8))], SILL, 15.3)
                holes += [self.niche(F, c + q * 4.15, 1.25, 11.65, 14.35, True) for q in (-1, 1)]
            elif side == self.plain:
                self.order(F, [(.1, .9), (3.0, 3.3), (n - 3.3, n - 3.0), (n - .9, n - .1)], SILL, 15.3, .08)
            self.wall(F, "stone", 0, n, EAVES, TOP, holes)
            F.box("stone", 0, n, EAVES, SILL - .55, 0, .12, (4,))
            F.box("stone", 0, n, SILL - .55, SILL, 0, .28, (4,))
            self.pediment(F, c, half, hole=over, back=6.2 if n > 15 else 9)
            if over is not None:
                w = (np.subtract(b, a) / n)
                mid = np.add(a, w * c)
                out = np.array([w[1], -w[0]])
                cuts.append(s.Polygon([mid + w * cut + out * 2, mid - w * cut + out * 2, mid - w * cut - out * 2, mid + w * cut - out * 2]))
            # The block behind the point of the gable
            m = np.add(a, np.subtract(b, a) / 2)
            m = m + (np.subtract(inside, m) / np.linalg.norm(np.subtract(inside, m))) * .75
            self.box("stone", m[0] - .7, m[0] + .7, m[1] - .7, m[1] + .7, APEX - 1.2, 20.05)
        cut = s.union_all(cuts)
        self.mould("stone", shape, [(.18, 15.35, 15.62), (.52, 15.62, 15.85), (.62, 15.85, TOP)], cut)
        # Solid parapets on the shoulders and a flat roof between them
        lane = [s.box(u0 - 1, (v0 + v1) / 2 - 6.6, u1 + 1, (v0 + v1) / 2 + 6.6)] if "walk" in faces else []
        parapet = shape.difference(shape.buffer(-.7, join_style="mitre")).difference(s.union_all(lane + [s.box((u0 + u1) / 2 - 5.6, v0 - 1, (u0 + u1) / 2 + 5.6, v1 + 1)]))
        self.solid("stone", parapet, TOP - .02, 16.95)
        for v in (v0 + 2.2, v1 - 2.2):
            self.box("stone", u0 + .02, u0 + 1.2, v - .65, v + .65, 16.9, 17.7)
        self.flat("lead", shape, TOP + .25)

    def under(self, block):
        """The walls behind the columns, at both ends of the walk."""
        F = self.front((21.9, 10), (21.9, -10.2), (30, 0)) if block == "north" else self.front((22.1, -66.7), (22.1, -86.8), (30, -76))
        c = 10 if block == "north" else F.length / 2
        holes = [self.window(F, c, 2.5, FLOOR, 5.4, 1, (3, 5), "dark" if block == "north" else "sash", trim=.4, out=.18, stone=AGED, fill="dark" if block == "north" else "glass")]
        for k in (-7.7, 7.7):
            holes.append(self.window(F, c + k, 1.35, 1.6, 5.3, 1, (3, 6), trim=.25, stone=AGED))
        for k in (-3.9, 3.9):
            shape = self.head(c + k, 1.35, 1.6, 5.3, 1, 6)
            F.reveal(AGED, shape, -.35); F.relief(AGED, shape, -.35, -.35, "none")
            holes.append(shape)
        self.wall(F, AGED, 0, F.length, 0, 7.3, holes)
        self.order(F, [(c + k + d - .32, c + k + d + .32) for k in (-9.4, -5.8, -1.95, 1.95, 5.8, 9.4) for d in ((-.4, .4) if abs(k) < 9 else (0,))], .5, CAP, .2, AGED)
        F.box(AGED, 0, c - 1.7, 0, .5, 0, .28, (4,)); F.box(AGED, c + 1.7, F.length, 0, .5, 0, .28, (4,))
        end = 34.3 if block == "north" else 34.9
        v = 10 if block == "north" else -86.8
        F = self.front((21.9, v), (end, v), (30, v - 5 if v > 0 else v + 5))
        at = lambda u: u - 21.9
        if block == "north":
            holes = [self.window(F, at(28.0), 2.5, FLOOR, 5.4, 1, (1, 1), trim=.4, out=.18, stone=AGED, fill="dark")]
            holes += [self.window(F, at(u), 1.5, 1.6, 5.6, 1, (3, 5), "lead", .25, stone=AGED) for u in (24.2, 31.85)]
        else:
            holes = [self.window(F, at(u), 1.5, a, b, 0, (3, 5), trim=.2, stone=AGED) for u in (24.2, 28.0, 31.85) for a, b in ((.6, 2.5), (3.9, 6.5))]
        self.wall(F, AGED, 0, end - 21.9, 0, 7.3, holes)
        self.order(F, [(at(u) - .35, at(u) + .35) for u in (22.4, 26.1, 29.9, 33.8)], 0, CAP, .2, AGED)

    # The long wings
    def basement(self, F, s0, s1, name="stone", centres=(), top=3.3, arch=.3, door=None, w=1.75, low=-.4, high=2.3, fine=True):
        """Rusticated courses, cut by the windows of the lowest floor. The courtyards have flat windows and no courses."""
        if not fine:
            self.lights(F, [c for c in centres if c != door], w, low, high, d=.02)
            centres = ()
        holes = [self.window(F, c, w, low, high, arch, (3, 4) if not arch else (2, 2), "dark" if arch else "sash", stone=AGED, depth=.35) for c in centres if c != door]
        if door is not None:
            holes.append(self.window(F, door, 1.6, -2.2, 1.6, 0, (1, 1), stone=AGED, trim=.3, fill="dark"))
        self.wall(F, AGED, s0, s1, DEEP, top, holes)
        if not fine:
            return
        keep = s.box(s0, -1.6, s1, top).difference(s.union_all([h.buffer(.12, join_style="mitre") for h in holes]) if holes else s.Point(0, 0))
        k = -1.6
        while k < top - .3:
            for q in s.get_parts(keep.intersection(s.box(s0, k + .3, s1, k + .4))):
                F.box(name, q.bounds[0], q.bounds[2], k, k + .87, 0, .06, (3, 4, 5))
            k += .95

    def great_bays(self, F, centres, s0, s1, name="stone", wood="lead", door=None, detail=True, skip=0):
        """The chapel and the Painted Hall: a tall round-headed window below a shallow curved one."""
        holes = [self.window(F, c, 1.85, 3.95, 9.15, 1, (4, 6) if detail else (2, 4), wood, .36 if detail else 0, .4, steps=6 if detail else 4) for c in centres[skip:]]
        holes += [self.window(F, c, 2.0, SILL + .1, 14.15, .3 if detail else 0, (4, 4) if detail else (2, 3), wood, .36 if detail else 0, .4) for c in centres]
        self.wall(F, name, s0, s1, 3.3, TOP, holes)
        for c in centres if detail else ():
            F.relief("stone", self.head(c, 3.1, 14.1, 14.82, .42).difference(self.head(c, 2.7, 13, 14.62, .36)), 0, .28)
        self.basement(F, s0, s1, "stone", centres[skip:], door=door, fine=detail)
        F.box("stone", s0, s1, 3.3, 3.62, 0, .16, (4,))
        F.box("stone", s0, s1, SILL - .7, SILL - .35, 0, .14, (4,))
        F.box("stone", s0, s1, SILL - .35, SILL, 0, .3, (4,))

    def plain_bays(self, F, centres, s0, s1, name="stone", detail=True, door=None, rows=(0, 1, 2, 3)):
        """The four floors of the wards: rusticated ground floor, tall windows, small square ones and a top row."""
        holes = []
        for c in centres:
            if 1 in rows:
                holes.append(self.window(F, c, 1.35, 3.95, 7.0, .22 if detail else 0, (3, 5) if detail else (2, 3), trim=.28 if detail else 0, out=.14))
            if 2 in rows:
                if detail:
                    holes.append(self.window(F, c, 1.25, 8.45, 9.65, 0, (3, 3)))
                else:
                    self.lights(F, [c], 1.25, 8.45, 9.65, d=.02)
            holes.append(self.window(F, c, 1.4, 12.1, 14.3, 0, (3, 4) if detail else (2, 3), trim=.26 if detail else 0))
            if detail and 1 in rows:
                F.box("stone", c - 1.15, c + 1.15, 7.45, 7.68, 0, .36, (4,))
                for k in (-.85, .85):
                    F.box("stone", c + k - .16, c + k + .16, 9.0, 10.2, 0, .24, (4,))
        self.wall(F, name, s0, s1, 3.2, TOP, holes)
        self.basement(F, s0, s1, "stone", centres, 3.2, 0, door, 1.35, .45, 2.35, detail)
        F.box("stone", s0, s1, 3.2, 3.45, 0, .16, (4,))
        F.box("stone", s0, s1, 10.7, SILL, 0, .22, (4,))

    def eaves(self, a, b, inside, high=PARAPET, rail=None, pitch=.6, past=(0, 0)):
        """The main cornice along one side of a wing, with a parapet on it."""
        F = self.front(a, b, inside)
        F.sweep("stone", [(0, 15.35), (.1, 15.35), (.2, 15.6), (.52, 15.64), (.62, 15.9), (.62, TOP), (-.7, TOP)], -past[0], F.length + past[1], any(past))
        if rail:
            F.box("stone", 0, F.length, TOP, 16.6, -.62, -.12, (0,))
            self.rail(F, rail, 16.6, BALUSTRADE, -.37, .2, pitch, pitch > 1)
        else:
            F.sweep("stone", [(0, TOP), (0, high - .15), (.1, high - .15), (.1, high), (-.6, high), (-.6, TOP)], 0, F.length, any(past))

    def roof(self, u0, u1, v0, v1, low, high, run, hip=(True, True)):
        """A lead roof with steep sides and a flat top."""
        a, b = (run if hip[0] else 0), (run if hip[1] else 0)
        A = [(u0, v0, low), (u1, v0, low), (u1, v1, low), (u0, v1, low)]
        long = u1 - u0 > v1 - v0
        if long:
            B = [(u0 + a, v0 + run, high), (u1 - b, v0 + run, high), (u1 - b, v1 - run, high), (u0 + a, v1 - run, high)]
        else:
            B = [(u0 + run, v0 + a, high), (u1 - run, v0 + a, high), (u1 - run, v1 - b, high), (u0 + run, v1 - b, high)]
        for i, n in enumerate(((0, -1, 1), (1, 0, 1), (0, 1, 1), (-1, 0, 1))):
            j = (i + 1) % 4
            self.quad("lead", A[i], A[j], B[j], B[i], np.array(n, float))
        self.quad("lead", *B, np.array([0, 0, 1.]))
        # Standing seams on the long sides
        n = int(max(u1 - u0, v1 - v0) / 4)
        for k in range(1, n):
            for near, far in ((0, 1), (3, 2)) if long else ((0, 3), (1, 2)):
                p = np.add(A[near], np.subtract(A[far], A[near]) * k / n)
                t = p.copy()
                if long:
                    if not B[near][0] <= p[0] <= B[far][0]:
                        continue
                    t[1], t[2] = B[near][1], high
                else:
                    if not B[near][1] <= p[1] <= B[far][1]:
                        continue
                    t[0], t[2] = B[near][0], high
                w, up = np.array((.07, 0, 0) if long else (0, .07, 0)), np.array([0, 0, .16])
                for k2 in (-1, 1):
                    self.quad("lead", p + w * k2, t + w * k2, t + up, p + up, w * k2)

    def chimney(self, u, v, y=21.0, a=.75, b=.75, low=16):
        self.box("stone", u - a, u + a, v - b, v + b, low, y - .25)
        self.box("stone", u - a - .12, u + a + .12, v - b - .12, v + b + .12, y - .25, y, under=True)

    def steps(self):
        """The flight outside the far end of the north colonnade, down to the lower square."""
        for k in range(8):
            self.box(AGED, 39 + k * .8, 39 + (k + 1) * .8, 10.15, 12.6, DEEP, -.28 * (k + 1) + .02)
        F = self.front((39, 12.6), (46, 12.6), (40, 10))
        F.relief("stone", s.Polygon([(0, DEEP), (6.6, DEEP), (6.6, -1.4), (0, .85)]), 0, .4)
        G = self.front((39, 12.6), (46, 12.6), (40, 20))
        G.relief("stone", s.Polygon([(0, DEEP), (6.6, DEEP), (6.6, -1.4), (0, .85)]), 0, 0, "none")

    def arcade_end(self, a, b, inside):
        """The end of a ward block: three deep arches between the ground floor and the top row, and a gable."""
        F = self.front(a, b, inside)
        n = F.length
        c = [n / 2 - 4.1, n / 2, n / 2 + 4.1]
        holes = []
        for q in c:
            arch = self.head(q, 2.8, 3.9, 10.2, 1)
            F.reveal("stone", arch, -.55)
            w = [self.window(F, q, 1.4, 4.2, 7.1, 0, (3, 6), d=-.55, depth=.15), self.window(F, q, 1.3, 8.5, 9.6, .25, (3, 2), d=-.55, depth=.15)]
            F.relief("stone", arch.difference(s.union_all(w)), -.55, -.55, "none")
            F.box("stone", q - 1.4, q + 1.4, 7.6, 7.85, -.55, -.25, (4,))
            holes += [arch, self.window(F, q, 1.4, 12.1, 14.3, 0, (3, 4), trim=.26)]
        self.wall(F, "stone", 0, n, 3.2, TOP, holes)
        for p, q in ((0, c[0] - 1.4), (c[0] + 1.4, c[1] - 1.4), (c[1] + 1.4, c[2] - 1.4), (c[2] + 1.4, n)):
            F.box("stone", p, q, 8.6, 8.85, 0, .1, (4,))
            F.box("stone", p, q, 3.8, 4.3, 0, .1, (4,))
        self.basement(F, 0, n, "stone", c, 3.2, 0, None, 1.35, .45, 2.35)
        F.box("stone", 0, n, 3.2, 3.8, 0, .18, (4,))
        F.box("stone", 0, n, 10.7, SILL, 0, .2, (4,))
        light = s.Point(n / 2, 17.1).buffer(.75, quad_segs=4)
        F.reveal("stone", light, -.3)
        F.relief("glass", light, -.3, -.3, "none")
        F.relief("stone", s.Point(n / 2, 17.1).buffer(1.05, quad_segs=4).difference(light), 0, .12)
        for k in (0, 60, 120):
            F.relief("sash", rotate(s.box(n / 2 - .75, 17.07, n / 2 + .75, 17.13), k, origin=(n / 2, 17.1)).intersection(light), -.27, -.27, "none")
        self.pediment(F, n / 2, n / 2 + .35, hole=light, back=6)
        self.box("stone", *(np.add(a, np.subtract(b, a) / 2)[0] - np.array([1.6, .2])), *sorted((np.add(a, b)[1] / 2 - .7, np.add(a, b)[1] / 2 + .7)), 18, 20.1)

    def corner_bay(self, F, s0, s1, name="stone"):
        """The end bay on the road: a rusticated arch below, a tall window and an oval one in a gable above."""
        c, n = (s0 + s1) / 2, s1 - s0
        arch = self.head(c, 3.3, DEEP, 8.6, 1, 10)
        F.reveal(AGED, arch, -.6)
        w = [self.window(F, c, 1.5, 3.9, 7.3, 1, (3, 6), trim=.3, d=-.6, depth=.2), self.window(F, c, 1.4, -.3, 2.4, 0, (1, 1), trim=.25, d=-.6, depth=.2, fill="dark")]
        F.relief(AGED, arch.difference(s.union_all(w)), -.6, -.6, "none")
        F.box("stone", c - 1.65, c + 1.65, 3.1, 3.4, -.6, -.35, (4,))
        for k in range(9):
            a = np.pi * (k + .5) / 9
            ray = s.Polygon([(c + r * np.cos(a + t), 6.95 + r * np.sin(a + t)) for r, t in ((1.65, -.13), (2.55 + .25 * (k % 2), -.1), (2.55 + .25 * (k % 2), .1), (1.65, .13))])
            F.relief("stone", ray, 0, .12)
        for q in (-1, 1):
            for k in range(8):
                x = c + q * (1.65 + (.35 if k % 2 else .5))
                h = .1 + k * .86
                F.box("stone", min(c + q * 1.65, x), max(c + q * 1.65, x), h, h + .5, 0, .12, (4,))
        over, recess = self.oval_window(F, c, 11.8, 14.9)
        self.wall(F, name, s0, s1, DEEP, TOP, [arch, recess])
        self.quoins(F, s0, s0 + 1.1, -1.6, 10.5, .12, .85)
        self.quoins(F, s1 - 1.1, s1, -1.6, 10.5, .12, .85)
        F.box("stone", s0, s1, 10.55, SILL, 0, .34, (4,))
        self.pediment(F, c, n / 2 + .3, hole=over, back=8)
        for a, b in ((s0, c - 1.6), (c + 1.6, s1)):
            F.sweep("stone", [(0, 15.35), (.1, 15.35), (.2, 15.6), (.52, 15.64), (.62, 15.9), (.62, TOP), (-.7, TOP)], a, b + (.62 if b == s1 else 0))
        q = F.at(c, 18, -.8)
        self.hexa("stone", [F.at(c - .7, 18, -.2), F.at(c + .7, 18, -.2), F.at(c + .7, 18, -1.6), F.at(c - .7, 18, -1.6),
                            F.at(c - .7, 20.1, -.2), F.at(c + .7, 20.1, -.2), F.at(c + .7, 20.1, -1.6), F.at(c - .7, 20.1, -1.6)])

    def shared(self, brick="stone"):
        """Everything that both courts have."""
        self.dome(); self.clock(True); self.clock(False)
        self.colonnade(); self.backs(brick); self.steps()
        self.plain = "south"
        self.pavilion(21.9, 34.3, -10.2, 10.12, {"walk": "arch", "north": "arch", "south": self.court_window})
        self.under("north")
        self.plain = "north"
        self.pavilion(22.1, 34.9, -86.92, -66.7, {"walk": "oval", "south": "oval", "north": "oval"})
        self.under("south")
        F = self.front((17.02, 15.0), (39.02, 15.0), (20, 5))                       # the basement front, with its door
        at = lambda u: u - 17.02
        F.box("stone", 0, 22, -.18, .02, -.2, .1)
        for u in (20.3, 24.2, 31.85, 35.7):
            F.relief("glass", s.box(at(u) - .45, -1.25, at(u) + .45, -.5), .01, .01, "none")
            F.relief("sash", s.box(at(u) - .45, -1.25, at(u) + .45, -.5).difference(s.union_all([s.box(at(u) + x - .17, -1.2 + y, at(u) + x + .1, -.88 + y) for x in (-.22, .06, .34) for y in (0, .36)])), .03, .03, "none")
        F.relief("dark", s.box(at(28) - .6, DEEP, at(28) + .6, -.35), .01, .01, "none")
        for q in (-1, 1):
            for k in range(4):
                x = at(28) + q * (.8 if k % 2 else .9)
                F.box("stone", x - .32, x + .32, -2.2 + k * .47, -1.85 + k * .47, 0, .22, (4,))
        F.box("stone", at(28) - 1.3, at(28) + 1.3, -.3, 0, 0, .35, (4,))


def simple(sign, point, extra):
    """The solid shape: the same plan and heights, without the small parts."""
    m = Court(sign, point)
    box = lambda name, *a, top=None, under=False: m.box(name, *a, top, under)
    # Colonnade: joined pairs, piers, the wall behind and a roof slab with a real underside
    u, north, south = 17.87, 14.1, -91.03
    wide = [28.0 + 3.84 * k for k in (-1.5, -.5, .5, 1.5)]
    # The viewer ends a wall .1 m below its top. Without a small rim people get in below the floor where the ground is .5 to .6 m lower.
    floor = ROOF.buffer(.3, join_style="mitre")
    m.sides(AGED, floor, DEEP, FLOOR + .13)
    m.flat(AGED, floor, FLOOR); m.flat(AGED, floor, DEEP, False)
    for v in SIDE[1:-1]:
        m.sides("stone", s.box(u - .36, v - .87, u + .36, v + .87), 0, 7)
    for v in (north, south):
        for a in wide:
            m.sides("stone", s.box(a - .87, v - .36, a + .87, v + .36), 0, 7)
    far = 38.17
    for a, b, du, dv in ((u, north, 1, -1), (u, south, 1, 0), (far, north, -1, 0), (far + .4, south, -1, 0)):
        foot = s.box(a - .45, b - .45, a + .45, b + .45)
        foot = foot.union(translate(foot, du * .97, 0)).union(translate(foot, 0, dv * .97) if dv else foot)
        m.sides("stone", foot, 0, 7)
    m.solid("stone", ROOF.buffer(.4, join_style="mitre"), CAP, EAVES, "lead", under=True)
    rim = ROOF.buffer(.1, join_style="mitre")
    edge = rim.difference(ROOF.buffer(-.45, join_style="mitre")).intersection(s.union_all([s.box(17, -92, 18.1, 15), s.box(17, 13.9, 39, 15), s.box(17, -92, 40, -90.8)]))
    m.solid("stone", edge, EAVES, RAIL, under=True)
    box("lead", 18.3, 26.3, -90.6, 13.7, EAVES - .1, 9.2 if sign < 0 else 8.8)
    if sign < 0:
        box("lead", 22.3, 26.3, -54.2, -23.5, 9.1, 10.45)
    for a, b, c in (((21.9, 10), (21.9, -10.2), 5), ((22.1, -66.7), (22.1, -86.8), 5), ((21.9, 10.12), (34.3, 10.12), -5), ((22.1, -86.92), (34.9, -86.92), 5)):
        F = m.front(a, b, (27 if a[0] == b[0] else a[0], a[1] + c))      # the shaded walls behind the columns
        m.lights(F, [F.length / 2], F.length, FLOOR, CAP, AGED)
    for v in (-13.45, -17.3, -59.65, -63.5):
        box(AGED, 22.3, 24.3, v - .9, v + .9, 0, 7)
    for a, b in ((-27.4, -20.7), (-56.2, -49.6)):
        box(AGED, 21.95, 27, a, b, 0, 7)
        if a > -30 or sign < 0:
            box("stone", 23.2, 26, (a + b) / 2 - 1.4, (a + b) / 2 + 1.4, EAVES - .1, 12.75)
            m.turned("stone", (24.6, (a + b) / 2), [(1.95, 12.7), (1.95, 13.1), (.6, 14.3), (.02, 15.5)], 4, np.pi / 4)
    box(AGED, 27.6, 28.3, -49.6, -27.4, 0, 7)
    m.gable((26.35, -29.1), (26.35, -47.9), (2, 0), EAVES - .2, 3.7)
    # Dome
    m.solid("stone", OCTAGON.buffer(.1, join_style="mitre"), TOP - .5, 20.85, "lead", True)
    drum = disc(5.3, 4).union(corners([(3.3, 3.3), (3.75, 5.6), (4.6, 5.6), (5.6, 4.6), (5.6, 3.75)]))
    m.sides("stone", drum, 20.8, 25.8)
    m.solid("stone", disc(5.95, 4).union(corners([(3.5, 3.5), (3.6, 6.2), (4.8, 6.2), (6.2, 4.8), (6.2, 3.6)])), 25.75, 27, "lead", True)
    for a in [a + b for a in range(0, 360, 90) for b in (-24, 0, 24)]:
        pts = [np.array(q.coords[0]) for q in (rotate(s.Point(DOME[0] + 5.45, b), a, origin=DOME) for b in (-.45, .45))]
        m.quad("glass", (*pts[0], 21.2), (*pts[1], 21.2), (*pts[1], 25.7), (*pts[0], 25.7), np.append((pts[0] + pts[1]) / 2 - DOME, 0))
    m.turned("stone", DOME, [(5.4, 26.9), (5.45, 29.3), (0.02, 29.32)], 12)
    m.turned("lead", DOME, [(5.4, 29.3), (5.4, 29.7), (4.8, 30.4), (4.5, 32), (3.4, 34.05), (1.6, 35.4), (1.5, 35.9)], 12)
    m.turned("stone", DOME, [(1.5, 35.9), (.94, 35.92), (.94, 37.9), (1.2, 38.4), (1.2, 38.7), (.02, 38.72)], 6)
    m.turned("gold", DOME, [(.8, 38.7), (.6, 39.6), (.33, 40), (.27, 42.9), (.02, 43)], 4)
    for n in (1, -1):
        F = m.front((26.6, 5.62 * n), (29.6, 5.62 * n), DOME)
        F.box("stone", -.2, 3.2, 27, 30, -1.5, 0)
        F.relief("dark", s.Point(1.5, 28.62).buffer(1.1, quad_segs=2), .03, .03, "none")
    # Pavilions
    for u0, u1, v0, v1 in ((21.9, 34.3, -10.2, 10.12), (22.1, 34.9, -86.92, -66.7)):
        m.solid("stone", s.box(u0, v0, u1, v1), DEEP, TOP, "lead", True)
        c, d = (v0 + v1) / 2, (u0 + u1) / 2
        m.gable((u0 - .4, c + 6.5), (u0 - .4, c - 6.5), (7, 0), TOP - .1, 3.4)
        m.gable((d - 6.4, v1 + .4), (d + 6.4, v1 + .4), (0, v0 - v1 - .8), TOP - .1, 3.4)
        for a, b in ((v0, v0 + 3.4), (v1 - 3.4, v1)):
            box("stone", u0, u0 + 1.2, a, b, TOP - .1, 16.95)
        north = v1 > 0
        w, top = (2.6, 15.9) if north else (1.7, 15)
        F = m.front((u0, v1), (u0, v0), (u0 + 5, c))
        m.lights(F, [F.length / 2], w, SILL, top)
        F = m.front((u0, v1 if north else v0), (u1, v1 if north else v0), (d, c))
        m.lights(F, [F.length / 2], w, SILL, top)
    # A ramp in place of the steps at the north end
    v, w, a, b, low = 10.1, 12.7, (38.9, FLOOR), (45.4, -2.2), -2.6
    m.quad("stone", (a[0], v, a[1]), (b[0], v, b[1]), (b[0], w, b[1]), (a[0], w, a[1]), np.array([0, 0, 1.]))
    m.quad("stone", (a[0], v, low), (b[0], v, low), (b[0], w, low), (a[0], w, low), np.array([0, 0, -1.]))
    for q, out in ((v, -1.), (w, 1.)):
        m.quad("stone", (a[0], q, a[1]), (b[0], q, b[1]), (b[0], q, low), (a[0], q, low), np.array([0, out, 0]))
    m.quad("stone", (b[0], v, b[1]), (b[0], w, b[1]), (b[0], w, low), (b[0], v, low), np.array([1., 0, 0]))
    extra(m)
    return m


def gable(self, a, b, run, y, rise):
    """A closed gabled roof. a to b is the foot of its front, and run is the way back from it."""
    m = (np.asarray(a, float) + b) / 2
    P = [(*a, y), (*b, y), (*m, y + rise)]
    Q = [(*np.add(p[:2], run), p[2]) for p in P]
    out, up = np.append(-np.asarray(run, float), 0), np.array([0, 0, 1.])
    self.quad("stone", *P, P[2], out)
    self.quad("stone", *Q, Q[2], -out)
    self.quad("lead", P[0], P[2], Q[2], Q[0], up)
    self.quad("lead", P[1], P[2], Q[2], Q[1], up)
    self.quad("stone", P[0], P[1], Q[1], Q[0], -up)


def arch(self, u, width, v, y, rise):
    """A closed curved gable that runs back from an end wall at u."""
    f = np.linspace(-1, 1, 7)
    line = [(v + width / 2 * k, y + rise * (np.sqrt(1.25 ** 2 - k ** 2) - .75) / .5) for k in f]
    for (a, h), (b, k) in zip(line, line[1:]):
        self.quad("lead", (u, a, h), (u, b, k), (u - 7, b, k), (u - 7, a, h), np.array([0, 0, 1.]))
        self.quad("stone", (u, a, y), (u, b, y), (u, b, k), (u, a, h), np.array([1., 0, 0]))
        self.quad("stone", (u - 7, a, y), (u - 7, b, y), (u - 7, b, k), (u - 7, a, h), np.array([-1., 0, 0]))
    self.quad("stone", (u, line[0][0], y), (u, line[-1][0], y), (u - 7, line[-1][0], y), (u - 7, line[0][0], y), np.array([0, 0, -1.]))


def hip(self, u0, u1, v0, v1, low, high, run):
    """A closed roof block with sloping long sides."""
    self.box("lead", u0, u1, v0, v1, low - .3, low, under=True)
    long = u1 - u0 > v1 - v0
    a, b = (0, run) if long else (run, 0)
    A = [(u0, v0, low), (u1, v0, low), (u1, v1, low), (u0, v1, low)]
    B = [(u0 + a, v0 + b, high), (u1 - a, v0 + b, high), (u1 - a, v1 - b, high), (u0 + a, v1 - b, high)]
    for i, n in enumerate(((0, -1, .5), (1, 0, .5), (0, 1, .5), (-1, 0, .5))):
        self.quad("lead", A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i], np.array(n, float))
    self.quad("lead", *B, np.array([0, 0, 1.]))


def lights(self, F, centres, w, h0, h1, name="glass", d=.06):
    """Flat dark window shapes just in front of a wall."""
    for c in centres:
        F.relief(name, s.box(c - w / 2, h0, c + w / 2, h1), d, d, "none")


Court.gable, Court.arch, Court.hip, Court.lights = gable, arch, hip, lights
