"""The parts that the models of Fitzroy Place share. This is the block of the old Middlesex Hospital, built new round its chapel in 2015 by
Sheppard Robson and Lifschutz Davidson Sandilands.

u goes along Mortimer Street from west to east, v goes into the block towards the north and z is above sea level, all in metres."""

import numpy as np
import shapely as s

from frame import Place

FOOT = 24.6
WHITE, RIB, GLASS, DARK, BRICK, STONE, SLATE, RAIL = "white", "white:shade", "glass", "dark", "brick", "stone", "slate", "rail"
LOOKS = {WHITE: (0xDAD8D1, 0, .75), RIB: (0xA9A69D, 0, .8), GLASS: (0x4A5B63, .1, .2), DARK: (0x2B2928, .1, .7), BRICK: (0xAE7E6E, 0, .9),
         STONE: (0xCEC5B4, 0, .9), SLATE: (0x6A6E74, 0, .85), RAIL: (0xB5C2BE, .1, .4)}
STOREY = 3.2


class Block(Place):
    def __init__(self, near, level, looks=None):
        super().__init__(looks or LOOKS, (529309.98, 181619.99), (529346.06, 181643.70), level)
        self.near = near

    def pane(self, w, s0, s1, z0, z1, n=1, d=0):
        """Glass in a dark frame."""
        if not self.near:
            w.relief(GLASS, s.box(s0, z0, s1, z1), d + .05, d + .05, "none")
            return
        w.relief(DARK, s.box(s0, z0, s1, z1), d + .02, d + .02, "none")
        for k in range(n):
            a, b = s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n
            w.relief(GLASS, s.box(a + .06, z0 + .07, b - .06, z1 - .07), d + .04, d + .04, "none")

    def ribs(self, w, s0, s1, z0, z1, d=0, pitch=.42):
        """The thin upright ribs of the metal panels, as lines of shade."""
        if self.near:
            n = max(1, round((s1 - s0) / pitch))
            for k in range(n):
                x = s0 + (k + .5) * (s1 - s0) / n
                w.relief(RIB, s.box(x - .05, z0, x + .05, z1), d + .015, d + .015, "none")

    def homes(self, w, floors, pitch=3.5, balconies=True, base=True, edge=.6):
        """The front of a block of flats: ribbed white panels, tall windows, and balconies at every second one."""
        n = max(1, round((w.length - 2 * edge) / pitch))
        step = (w.length - 2 * edge) / n
        for j, z in enumerate(floors):
            for k in range(n):
                c = edge + (k + .5) * step
                self.pane(w, c - .85, c + .85, z + .1, z + 2.45, 2)
                if self.near and k + 1 < n:
                    self.ribs(w, c + 1.0, c + step - 1.0, z - .3, z + 2.7)
                if balconies and (k + j // 2) % 2 == 0:
                    x0, x1 = c - 1.6, c + 1.6
                    if self.near:
                        w.box(WHITE, x0, x1, z - .25, z, 0, 1.5, (4,))
                        w.box(RAIL, x0, x1, z, z + 1.05, 1.4, 1.5, (0,))
                        for x in (x0, x1 - .1):
                            w.box(RAIL, x, x + .1, z, z + 1.05, 0, 1.4, (0, 2, 4))
                    else:
                        w.box(WHITE, x0, x1, z - .25, z + 1.0, 0, 1.3, (4,))
        if base:
            for k in range(n):
                c = edge + (k + .5) * step
                self.pane(w, c - 1.25, c + 1.25, 27.9, 30.6, 2)


def flats(m, ring, steps):
    """A white block of flats that follows the ones on the west side of the garden. steps lists boxes in plan and the heights of their roofs."""
    shape = s.geometry.polygon.orient(s.Polygon(ring))
    low = FOOT
    for x0, y0, x1, y1, top in steps:
        part = shape.intersection(s.box(x0, y0, x1, y1)).buffer(0 if low == FOOT else -.03, join_style="mitre")
        m.block(WHITE, part, low, top, SLATE)
        path = np.asarray(s.geometry.polygon.orient(part).exterior.coords)
        floors = [z for z in (31.3 + k * STOREY for k in range(11)) if low - .2 < z < top - 2.7]
        for a, b in zip(path, path[1:]):
            way = b - a
            w = m.front(a, b, (a + b) / 2 + np.array([-way[1], way[0]]))
            if w.length > 6:
                garden = m.near and w.out[1] < -.9 or w.out[0] < -.9 and b[0] < 20
                m.homes(w, floors, 4.2, garden, low == FOOT)
        low = top - .05
