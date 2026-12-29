"""Street blocks. Heights relative to the generator's ground around each outline."""
from pathlib import Path

import numpy as np
from shapely import Polygon
from shapely.geometry.polygon import orient

from kit import Front, Model


class Block(Model):
    def __init__(self, far):
        super().__init__({"brick": (0x906855, 0, .9), "stock": (0xA5987B, 0, .86),
                          "stone": (0xC3B8A3, 0, .84), "white": (0xD6D2C8, 0, .77),
                          "glass": (0x34434A, .11, .26), "iron": (0x36383A, .18, .68),
                          "roof": (0x656769, .1, .77), "red": (0x8E3232, 0, .72)})
        self.far = far

    def walls(self, ring, mat, h, lo=-5):
        self.prism(mat, ring, lo, h, "roof")
        points = list(orient(Polygon(ring)).exterior.coords)
        for a, b in zip(points, points[1:]):
            x, y = np.subtract(b, a)
            yield Front(self, a, b, a + np.array([-y, x]))

    def windows(self, f, base, top, rows, pitch, trim):
        n = max(1, round(f.length / pitch))
        w = f.length / n
        step = (top - base) / rows
        for z in np.linspace(base, top, rows + 1)[:-1]:
            f.box("glass", .12 * w, f.length - .12 * w, z, z + .68 * step, 0, .066)
            if not self.far:
                f.box(trim, .08 * w, f.length - .08 * w, z - .13, z, 0, .2)
                f.box(trim, .12 * w, f.length - .12 * w, z + .5 * step, z + .5 * step + .06, .066, .12)
        if not self.far:
            for i in range(1, n):
                x = i * w
                f.box(trim, x - w * .12, x + w * .12, base - .14, top, .04, .22)
            for i in range(n):
                x = (i + .5) * w
                f.box(trim, x - .035, x + .035, base, top - .32 * step, .065, .1)


    def tint(self, name, colour):
        """One more colour. The part of the name before the colon picks the texture."""
        self.materials[name] = (colour, 0, .84)
        self.tris[name] = []

    def grid(self, f, s0, s1, z0, z1, rows, pitch, wide, sill, high, wall, frame="white", cols=2, panes=2, depth=.2):
        """Separate windows in a plain wall. The wall stands in front of long strips of glass, and leaves them open."""
        n = max(1, round((s1 - s0) / pitch))
        w, step = (s1 - s0) / n, (z1 - z0) / rows
        side = (w - wide) / 2
        flat = (0, 1, 3, 4, 5)
        if self.far:
            for z in z0 + step * np.arange(rows) + sill:
                f.box("glass", s0, s1, z, z + high, 0, .06, flat)
            for x in s0 + w * np.arange(n + 1):
                f.box(wall, max(s0, x - side), min(s1, x + side), z0, z1, 0, .12, flat)
            return []
        for r in range(rows):
            z = z0 + r * step
            f.box("glass", s0, s1, z + sill, z + sill + high, 0, .04, (0, 1, 4))
            f.box(wall, s0, s1, z + sill + high, z + step + (sill if r < rows - 1 else 0), 0, depth - .01, (4,))
            for k in range(1, panes):
                h = z + sill + high * k / panes
                f.box(frame, s0, s1, h - .035, h + .035, .04, .08, (3, 4, 5))
            for h in (z + sill, z + sill + high - .07):
                f.box(frame, s0, s1, h, h + .07, .04, .1, (3, 4, 5))
        f.box(wall, s0, s1, z0, z0 + sill, 0, depth - .01, (4,))
        for i in range(n + 1):
            x = s0 + i * w
            f.box(wall, max(s0, x - side), min(s1, x + side), z0, z1, 0, depth, (4,))
        for i in range(n):
            x = s0 + i * w + side
            for k in range(cols + 1):
                c = x + wide * k / cols
                t = .07 if k in (0, cols) else .04
                f.box(frame, c - t, c + t, z0 + sill, z1 - step + sill + high, .04, .09, (0, 1, 4))
        return [s0 + i * w for i in range(n + 1)]


def build(script, draw):
    p = Path(script)
    for far in (False, True):
        m = Block(far)
        draw(m)
        m.save(p.with_name(p.stem + ("-far" if far else "") + ".glb"))
