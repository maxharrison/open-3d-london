"""South Bank buildings on the grid of Waterloo Bridge. Heights above 4 m OD."""
from pathlib import Path

import numpy as np

from kit import Model, Wall

U = np.array([np.sqrt(.75), .5])
V = np.array([-.5, np.sqrt(.75)])


class Bank(Model):
    def __init__(self, far):
        # The viewer gives stucco the fine-grained relief of the render scan.
        super().__init__({"stucco": (0x777875, 0, .95), "stucco:lip": (0x919290, 0, .92),
                          "concrete": (0xA69F92, 0, .86), "edge": (0xC0BCB0, 0, .85),
                          "dark": (0x4A4743, .15, .8), "glass": (0x354750, .12, .24),
                          "steel": (0x929795, .45, .5), "roof": (0x726F66, 0, .82),
                          "ochre": (0xDBA136, 0, .7), "red": (0xAE4E34, 0, .8)})
        self.far = far
        self.face = Wall(self, (0, 0), U, -V)
        self.box = self.face.box

    def slab(self, mat, z, top, ring):
        self.prism(mat, [x * U + y * V for x, y in ring], z, top)

    def stairs(self, start, end, width, lo, hi):
        a, b = (x * U + y * V for x, y in (start, end))
        f = Wall(self, a, b, a)
        w = width / 2
        n = int(np.ceil((hi - lo) / .175))
        if self.far:
            self.hexa("stucco", [f.at(t, z + j, d) for j in (-.5, 0)
                                   for t, z, d in [(0, lo, -w), (f.length, hi, -w), (f.length, hi, w), (0, lo, w)]])
            return
        for j in range(n):
            z = lo + (hi - lo) * (j + 1) / n
            f.box("stucco", j * f.length / n, (j + 1) * f.length / n, z - .6, z, -w, w)
        for d in (-w + .08, w - .08):
            f.beam("steel", (0, lo + 1), (f.length, hi + 1), .08, .08, d)
            for t in np.linspace(0, f.length, 8):
                z = lo + (hi - lo) * t / f.length
                f.box("steel", t, t + .06, z - .1, z + 1, d - .03, d + .03)

    def front(self, start, end, inside, lo, hi, bays):
        a, b, c = (x * U + y * V for x, y in (start, end, inside))
        f = Wall(self, a, b, c)
        f.box("glass", 0, f.length, lo, hi, -.16, .04)
        if not self.far:
            for x in np.linspace(0, f.length, bays + 1):
                f.box("steel", x - .05, x + .05, lo, hi, .04, .18)
            f.box("steel", 0, f.length, hi - .8, hi - .71, .04, .17)


def build(script, draw):
    p = Path(script)
    for far in (False, True):
        m = Bank(far)
        draw(m)
        m.save(p.with_name(p.stem + ("-far" if far else "") + ".glb"))
