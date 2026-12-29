"""BFI IMAX. Surveyed crown at 33.5 m OD, outer screen at 29 m.
The advertising wrap is omitted. The glazing grid and truss spacing are estimates."""
from pathlib import Path

import numpy as np

from kit import Model, Wall


def cinema(far):
    m = Model({"glass": (0x596E76, .12, .24), "steel": (0xA5ACAE, .47, .44),
               "roof": (0x898F90, .3, .7), "dark": (0x30383E, .18, .6),
               "panel": (0x536167, .18, .49)})
    def ring(r, n):
        t = np.arange(n) * (2 * np.pi / n) + .046
        return np.stack((r * np.cos(t) - .2, .36 + r * np.sin(t)), axis=1)

    def sides(r, n):
        points = ring(r, n)
        return zip(points, np.roll(points, -1, axis=0))

    n = 40 if far else 100
    m.prism("dark", ring(20, n), -5, 24.2)
    m.prism("glass", ring(22.26, n), 4.7, 24.83, "roof")
    for h in (4.57, 24.84):
        m.prism("steel", ring(22.45, n), h, h + .16)
    for j, (a, b) in enumerate(sides(22.35, n)):
        f = Wall(m, a, b, (0, 0))
        f.box("steel", -.045, .045, 4.5, 25, -.16, .09)
        if far:
            continue
        if j % 5 == 0:
            f.box("dark", -.11, .11, 4.45, 25, .1, .23)
        for z in np.linspace(6, 23.8, 10):
            f.box("steel", 0, f.length, z, z + .048, -.08, .01, skip=(0, 1, 3, 5))
    if not far:
        for a, b in sides(22.58, 40):
            f = Wall(m, a, b, (0, 0))
            for z in (5, 10, 15, 20):
                f.beam("steel", (0, z), (f.length, z + 5), .065, .08, .03)
                f.beam("steel", (f.length, z), (0, z + 5), .065, .08, .03)
        for a, b in sides(20.05, 40):
            f = Wall(m, a, b, (0, 0))
            f.box("glass", 0, f.length, -2, 4.5, -.2, .05)
            f.box("steel", -.08, .08, -2, 4.6, .06, .24)
    for a, b in sides(19.3, 32 if far else 80):
        def point(p, t):
            return [p[0] * t, 29.5 - 5.2 * t * t, -p[1] * t]
        ts = np.linspace(0, 1, 4 if far else 10)
        for l, r in zip(ts, ts[1:]):
            m.add("roof", [point(a, l), point(a, r), point(b, r)])
            if l:
                m.add("roof", [point(a, l), point(b, r), point(b, l)])
    return m


here = Path(__file__)
cinema(False).save(here.with_suffix(".glb"))
cinema(True).save(here.with_name(here.stem + "-far.glb"))
