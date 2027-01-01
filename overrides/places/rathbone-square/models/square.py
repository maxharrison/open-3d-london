"""The parts that both models of Rathbone Square share: Make Architects' offices and flats of 2017 round a garden between Rathbone Place and
Newman Street, with walls of thin pale brick and upper storeys of brown metal.

u goes along Newman Street from north to south, v goes from Newman Street to Rathbone Place in the east and z is above sea level, all in
metres."""

import numpy as np
import shapely as s

from frame import Place

FOOT, STREET = 24.4, 26.85
BRICK, BRONZE, TILE, GLASS, METAL, DARK, GREEN, ROOF = "brick", "bronze", "bronze:light", "glass", "metal", "dark", "green", "roof"
LOOKS = {BRICK: (0xD2C6B3, 0, .9), BRONZE: (0x564840, .3, .5), TILE: (0x6F6153, .3, .5), GLASS: (0x46565E, .1, .2), METAL: (0xD9D5CC, .2, .5),
         DARK: (0x2A2B2D, .1, .7), GREEN: (0x6A9C86, 0, .4), ROOF: (0x8C8C88, 0, .9)}


class Square(Place):
    def __init__(self, near, level):
        super().__init__(LOOKS, (529482.84, 181449.35), (529522.0, 181368.67), level)
        self.near = near

    def mass(self, look, shape, z0, z1, roof=ROOF):
        """A block with a dark edge round its roof."""
        shape = s.box(*shape) if isinstance(shape, tuple) else s.Polygon(shape)
        self.sides(look, shape, z0, z1)
        self.flat(roof, shape, z1)
        if self.near:
            ring = np.asarray(s.geometry.polygon.orient(shape).exterior.coords)[:-1]
            self.sweep(DARK, ring, [(0, z1 - .15), (.07, z1 - .15), (.07, z1 + .04), (-.3, z1 + .04), (-.3, z1)], True)

    def prism(self, w, name, plan, h0, h1):
        """An upright block in front of a wall. plan lists (s, d) from left to right."""
        for (p, d), (q, e) in zip(plan, plan[1:]):
            t = np.array([w.at(p, h0, d), w.at(q, h0, e), w.at(q, h1, e), w.at(p, h1, d)])
            self.add(name, t[[[0, 1, 2], [0, 2, 3]]])
        for h, turn in ((h1, 1), (h0, -1)):
            t = np.array([w.at(p, h, d) for p, d in plan])
            self.add(name, np.array([[t[0], t[k], t[k + 1]] for k in range(1, len(t) - 1)])[:, ::turn])

    def group(self, w, s0, s1, rows, frame=True):
        """Windows one above the other in one frame, with metal between them."""
        z0, z1 = rows[0][0], rows[-1][1]
        if not self.near:
            for a, b in rows:
                w.relief(GLASS, s.box(s0, a, s1, b), .05, .05, "none")
            return
        hole = s.box(s0, z0, s1, z1)
        if frame:
            w.relief(METAL, hole.buffer(.16, join_style="mitre").difference(hole), 0, .12)
        w.relief(METAL if frame else DARK, hole, .02, .02, "none")
        n = max(1, round((s1 - s0) / 2.4))
        for a, b in rows:
            for k in range(n):
                p, q = s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n
                w.relief(DARK, s.box(p, a, q, b), .035, .035, "none")
                w.relief(GLASS, s.box(p + .06, a + .06, q - .06, b - .06), .05, .05, "none")

    def tiles(self, w, s0, s1, z0, z1, seed):
        """Lighter plates between the brown ones."""
        if self.near:
            random = np.random.default_rng(seed)
            n, m = max(1, round((s1 - s0) / .7)), max(1, round((z1 - z0) / 1.25))
            for i in range(n):
                for k in range(m):
                    if random.random() < .33:
                        a, b = s0 + (s1 - s0) * i / n, z0 + (z1 - z0) * k / m
                        w.relief(TILE, s.box(a, b, a + (s1 - s0) / n, b + (z1 - z0) / m), .012, .012, "none")

    def tunnel(self, a, b, half, spring, seed=0):
        """An open passage under an arch, lined with green tiles and rings of light. a and b are the middles of its mouths."""
        a, b = np.array(a, float), np.array(b, float)
        angle = np.linspace(0, np.pi, 13 if self.near else 5)
        arch = [(half, FOOT), *zip(half * np.cos(angle), spring + half * np.sin(angle)), (-half, FOOT)]
        def ring(name, t0, t1, grow):
            p, q = a + (b - a) * t0, a + (b - a) * t1
            scale = 1 - grow / half
            for (x, z), (y, h) in zip(arch, arch[1:]):
                x, y, z, h = x * scale, y * scale, spring + max(0, z - spring) * scale if z > spring else z, spring + max(0, h - spring) * scale if h > spring else h
                way = (-(x + y) / 2, 0, spring - (z + h) / 2 if max(z, h) > spring else 0)
                self.face(name, [(p[0] + x, p[1], z), (p[0] + y, p[1], h), (q[0] + y, q[1], h), (q[0] + x, q[1], z)], way)
        ring(GREEN, 0, 1, 0)
        if self.near:
            long = np.linalg.norm(b - a)
            for k in range(int(long / 1.3)):
                t = (.9 + k * 1.3) / long
                ring(METAL, t, t + .1 / long, .03)
                if k % 3 == 2:
                    ring(DARK, t + .5 / long, t + .75 / long, .03)
            for q in (-1, 1):                # the dark foot of both walls
                n = q * (half - .05)
                self.face(DARK, [(a[0] + n, a[1], FOOT), (b[0] + n, b[1], FOOT), (b[0] + n, b[1], 27.4), (a[0] + n, a[1], 27.4)], (-q, 0, 0))

    @staticmethod
    def arch(c, half, spring, steps=12):
        t = np.linspace(0, np.pi, steps + 1)
        return s.Polygon([(c - half, FOOT - 1), (c + half, FOOT - 1), *zip(c + half * np.cos(t), spring + half * np.sin(t))])

    def mouth(self, w, c, half, spring):
        """The thick green ring round a mouth."""
        if self.near:
            w.relief(GREEN, self.arch(c, half + .3, spring).difference(self.arch(c, half, spring)).intersection(s.box(-99, STREET - .6, 199, 99)), -.05, .3)
