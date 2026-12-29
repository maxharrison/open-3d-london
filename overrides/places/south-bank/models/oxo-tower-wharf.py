"""Oxo Tower Wharf. The wings change bearing on either side of the tower.
Survey crest 61 m OD and parapets 35 m. Plain openings replace lettering."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Model, Wall


def wharf(far):
    m = Model({"copper": (0x599089, .25, .57), "brick": (0x8C624E, 0, .85), "stone": (0xC9BCA5, 0, .8),
               "glass": (0x34454B, .08, .27), "dark": (0x373C40, .3, .55),
               "metal": (0x9EABAD, .32, .5), "roof": (0x696968, 0, .85)})
    a = np.radians(6)
    u, v = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
    axis = Wall(m, (0, 0), u, -v)
    b = axis.box
    def volume(mat, ring, lo, hi):
        # Two through passages at the foot of the tower, OSM ways
        # 464998279 and 464998281. Leave the upper floors continuous.
        lower = s.Polygon(ring)
        for x in (-4.5, 5.6):
            lower = lower.difference(s.box(x - 1.55, -15, x + 1.55, 14))
        for piece in s.get_parts(lower):
            m.prism(mat, [x * u + y * v for x, y in list(piece.exterior.coords)[:-1]], lo, 3.65)
        m.prism(mat, [x * u + y * v for x, y in ring], 3.65, hi, "roof")
    volume("brick", [(-40, -12), (16, -10), (40, -12), (41, 1), (15, 4), (-41, 1)], -4, 28.7)
    volume("glass", [(-37, .9), (15, 3.6), (38, 1), (38, 7), (17, 8), (-37, 6.5)], -4, 29.3)
    for x in (-40, 36):
        b("brick", x, x + 4, -4, 32.2, -12, 1)
        b("stone", x - .12, x + 4.12, 32.2, 32.5, -12.12, 1.12)
    for x, d, y, e, bays in [(-37, 6.5, 17, 8, 18), (17, 8, 38, 7, 7)]:
        f = Wall(m, x * u + d * v, y * u + e * v, -v)
        for z in (4, 7.4, 10.8, 14.2, 17.6, 21, 24.4, 27.8, 30.4):
            f.box("stone", 0, f.length, z - .32, z, -.3, 2.65)
            if not far:
                f.box("dark", 0, f.length, z, z + .12, 2.48, 2.63)
                f.box("metal", 0, f.length, z + .96, z + 1.03, 2.5, 2.61)
                for t in np.linspace(0, f.length, bays + 1):
                    f.box("dark", t, t + .055, z, z + 1, 2.5, 2.58)
        for t in np.linspace(0, f.length, bays + 1):
            f.box("brick", t - .19, t + .19, 3.65, 27.8, -.13, .44)
            if not far:
                f.box("metal", t - .07, t + .07, 3.8, 30.4, 2.33, 2.49)
                if t > 1:
                    f.box("metal", t - 1.54, t - 1.46, 0, 29.4, -.03, .14)
        f.box("glass", 0, f.length, 27.8, 30.2, -4, .2)
    for x, d, y, e in [(-40, -12, 16, -10), (16, -10, 40, -12)]:
        f = Wall(m, x * u + d * v, y * u + e * v, v)
        for z in range(3, 28, 3):
            f.box("glass", .5, f.length - .5, z, z + 1.7, 0, .09)
        if not far:
            for t in np.arange(1, f.length, 2.7):
                f.box("brick", t, t + .57, 0, 28.7, .08, .23)
    # The lidar terrain dips towards the water. Carry the Queen's Walk
    # past the wharf at the level of its approaches, with a break at the jetty.
    for x, y, d, e in [(-41, 16, 10.8, 13.8), (16, 44, 13.8, 13.9)]:
        for mat, low, high, width in [("stone", -6, .22, 5), ("dark", .22, .37, .15)]:
            m.hexa(mat, [axis.at(t, h, r) for h in (low, high)
                         for t, r in ((x, d - width), (y, e - width), (y, e), (x, d))])
        if not far:
            for t in np.arange(x, y, 1.6):
                r = d + (e - d) * (t - x) / (y - x)
                if not 1 < t < 5:
                    b("dark", t, t + .075, .26, 1.36, r - .12, r)
            for l, r in [(x, 1), (5, y)] if x < 1 else [(x, y)]:
                for h in (.73, 1.33):
                    m.beam("dark", axis.at(l, h, d + (e - d) * (l - x) / (y - x) - .06),
                                axis.at(r, h, d + (e - d) * (r - x) / (y - x) - .06), .06, .06, [0, 1, 0])
    # Setbacks and a square lantern. No letterforms in the openings.
    for w, z, h in [(3.6, 28, 37), (3.24, 37, 48), (2.82, 48, 51), (1.6, 51, 56.8)]:
        b("stone" if w > 2 else "copper", .6 - w, .6 + w, z, h, -w, w)
        b("stone", .45 - w, .75 + w, h, h + .29, -w - .15, w + .15)
    for i in range(4):
        p, q = [(u, v), (v, -u), (-u, -v), (-v, u)][i]
        f = Wall(m, .6 * u, .6 * u + p, .6 * u - q)
        f.box("glass", -2.35, 2.35, 38.3, 47, 3.24, 3.31)
        for x in (-2.7, 2.7):
            f.box("stone", x - .21, x + .21, 36, 48, 3.22, 3.52)
        f.box("dark", -.79, .79, 51.6, 55.95, 1.6, 1.68)
        if not far:
            for z in (40.9, 44.2, 46.95):
                f.box("stone", -2.4, 2.4, z, z + .2, 3.3, 3.48)
    return m


here = Path(__file__)
wharf(False).save(here.with_suffix(".glb"))
wharf(True).save(here.with_name(here.stem + "-far.glb"))
