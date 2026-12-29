"""Buildings of Southbank Place. OSM vertices relative to each entry, in metres."""
from pathlib import Path

import numpy as np
from shapely import Polygon

from kit import Model, Wall


class Place(Model):
    def __init__(self, far):
        super().__init__({"stone": (0xC7C1B1, 0, .81), "dark": (0x34383B, .27, .46),
                          "metal": (0x8C908E, .37, .49), "glass": (0x374854, .14, .23),
                          "bronze": (0x847262, .3, .56), "roof": (0x676962, .1, .87),
                          "green": (0x41615F, .1, .25), "brick": (0x846051, 0, .82)})
        self.far = far

    def faces(self, ring):
        p = Polygon(ring).centroid.coords[0]
        return [Wall(self, a, b, p) for a, b in zip(ring, ring[1:] + ring[:1])]

    def office(self, ring, height, floors, exposed, frame):
        self.prism("glass", ring, -4, height, "roof")
        for i, f in enumerate(self.faces(ring)):
            if i not in exposed:
                continue
            f.box(frame, 0, f.length, height - .75, height + .15, -.12, .34)
            bays = max(1, round(f.length / 6))
            for x in np.linspace(0, f.length, bays + 1):
                f.box(frame, x - .17, x + .17, -2, height, 0, .45)
            if self.far:
                continue
            for x in np.linspace(0, f.length, bays * 4 + 1):
                f.box("metal", x - .044, x + .044, 0, height, 0, .14)
            for h in np.linspace(5.5, height, floors)[:-1]:
                f.box("dark", 0, f.length, h - .67, h + .08, 0, .19)
                f.box(frame, 0, f.length, h, h + .14, .18, .38)

    def apartments(self, ring, height, floors, bays):
        ring = list(Polygon(ring).buffer(-.62, join_style="mitre").exterior.coords)[:-1]
        self.prism("glass", ring, -4, height, "roof")
        crown = height - 10
        for f in self.faces(ring):
            w = f.length / bays
            for i in range(bays + 1):
                x = i * w
                heavy = i in (0, bays, 2, bays - 2)
                r = .38 if heavy else .14
                f.box("stone" if heavy else "bronze", x - r, x + r, -2, height, 0, .78 if heavy else .38)
                if not self.far:
                    f.box("dark", x - .08, x + .08, 0, height, .35, .53)
                    if i < bays:
                        f.box("metal", x + w * .52, x + w * .52 + .07, 0, height, 0, .19)
            f.box("stone", 0, f.length, height - .8, height + .11, -.1, .8)
            f.box("stone", 0, f.length, crown - .6, crown + .2, 0, .72)
            if self.far:
                continue
            for j, z in enumerate(np.linspace(5, crown, floors - 2)[:-1]):
                f.box("dark", 0, f.length, z - .68, z, 0, .23)
                f.box("bronze", 0, f.length, z, z + .13, .2, .41)
                for x in (0, f.length - w):
                    f.box("stone", x, x + w, z - .22, z, .31, .75)
                    f.box("green", x, x + w, z, z + .99, .43, .55)
            for x in np.arange(.65, f.length, .55):
                f.box("dark", x, x + .065, crown + .1, height - .75, .04, .29)


def build(script, draw):
    p = Path(script)
    for far in (False, True):
        m = Place(far)
        draw(m)
        m.save(p.with_name(p.stem + ("-far" if far else "") + ".glb"))
