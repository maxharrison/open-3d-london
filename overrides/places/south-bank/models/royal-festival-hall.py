"""Royal Festival Hall. Across the river front, towards the Thames and above OD.
The survey gives the roof sections, terrace and wings. The rear bays and the
depths of the recesses are estimates. The two river stairs follow OSM."""
from pathlib import Path

import numpy as np

from kit import Model, Wall


def hall(far):
    m = Model({"stone": (0xCEC8B9, 0, .85), "glass": (0x405058, .1, .23),
               "metal": (0xA9ACAA, .4, .44), "roof": (0x797977, .15, .7),
               "dark": (0x343638, .25, .53), "deck": (0x928C85, 0, .85),
               "clear": (0x65959E, .1, .23), "ochre": (0xD8A533, 0, .7)})
    a = np.radians(57)
    u = np.array([np.cos(a), np.sin(a)])
    v = np.array([-u[1], u[0]])
    f = Wall(m, (0, 0), u, -v)
    b = f.box

    # The auditorium rises through the foyer roof. Its crown falls at the back.
    b("stone", -31, 33, 0, 26.8, -40, 34)
    b("roof", -30.9, 32.9, 26.8, 26.95, -39.9, 33.9)
    xs = np.linspace(-18, 20, 11 if far else 33)
    for x, y in zip(xs, xs[1:]):
        for p, q in [(-32, -13), (-13, 26)]:
            def crown(t, d):
                return 37.2 - 4.35 * ((t - 1) / 19) ** 2 + min(0, d + 13) * .14
            for mat, lo, hi in [("stone", None, 0), ("roof", 0, .19)]:
                m.hexa(mat, [f.at(t, 26.8 if z is None else crown(t, d) + z, d)
                             for z in (lo, hi) for t, d in ((x, p), (y, p), (y, q), (x, q))])
    for x in (-27, 25):
        b("roof", x, x + 5, 26.9, 31.1, 7, 22)
        if not far:
            for d in range(8, 22):
                b("metal", x - .1, x + 5.1, 31.1, 31.24, d, d + .12)

    # The two storeys of glazing have different radii and different bay widths.
    b("glass", -30, 32, 0, 11.1, 34, 35)
    for x in (-36, 37):
        b("stone", x - .35, x + .35, 11, 27, -39, 38.3)
        b("stone", x - 4 if x > 0 else x, x if x > 0 else x + 5, 0, 26.9, -39, 32)
    bay = 4.88 if far else 2.44
    for i in range(15 if far else 30):
        x = -36 + i * bay
        d = 39.6 - .0011 * (x + 1) ** 2
        for mat, h, k, outset in (("stone", 11, 12.25, .23), ("glass", 12.25, 20, 0),
                                   ("stone", 20, 22, .27), ("stone", 25.9, 27.1, .34)):
            b(mat, x, x + bay, h, k, 33.9, d + outset)
        if not far:
            b("metal", x - .058, x + .058, 12.2, 20, d - .2, d + .18)
            for z in (14.85, 18.48, 19.55):
                b("metal", x, x + bay, z, z + .075, d - .02, d + .1)
            b("dark", x, x + bay, 19.58, 19.97, d, d + .02)
    b("glass", -29, 31, 22, 25.9, 34, 36.5)
    for x in (-35, 31):
        b("deck", x, x + 5, 22, 25.9, 34, 36.5)
    for x in range(-23, 26, 8):
        b("stone", x - .26, x + .26, 22, 25.9, 36.4, 38.8)
        b("stone", x - .33, x + .33, 7.95, 11, 37, 38.2)
    if not far:
        for x in np.arange(-29, 31, 1.25):
            b("metal", x, x + .06, 22, 25.9, 36.5, 36.73)
        for x in (-27, -15, 15, 27):
            b("ochre", x - .7, x + .7, 8, 11, 35, 38.5)
        for x in range(-29, 32, 2):
            b("metal", x, x + .07, 8, 11, 35, 35.14)
        for x in (-36.4, 37.4):
            for d in (-36, -18, 3, 18):
                b("dark", x - .1, x + .1, 23.5, 24.85, d, d + 10)
                for j in range(11):
                    b("metal", x - .16, x + .16, 23.5, 24.85, d + j, d + j + .08)
        for z in (8, 14, 21):
            b("glass", -29, 31, z, z + 3, -40.1, -40)
            for x in range(-29, 32, 2):
                b("metal", x, x + .1, z, z + 3, -40.27, -40)

    # Shop fronts under the terrace. Keep a landing behind each stair.
    b("glass", -40, 39, 0, 7.56, 35, 44)
    b("deck", -44, 45, 7.56, 8, 31, 45)
    for x, y in [(-44, -25), (-19, 21), (27, 45)]:
        b("glass", x, y, 0, 7.56, 44, 54.5)
        b("deck", x, y, 7.56, 8, 45, 56)
        b("dark" if far else "clear", x, y, 8, 9.04, 55.8, 56)
        if not far:
            b("metal", x, y, 9.04, 9.13, 55.76, 56.04)
            for t in np.arange(x, y, 1.6):
                b("dark", t, t + .07, 8, 9.05, 55.76, 56)
                b("metal", t, t + .08, 3.6, 7.56, 54.5, 54.62)
            b("dark", x, y, 7, 7.55, 54.5, 55)
    for x in (-25, 21):
        if far:
            m.hexa("deck", [f.at(t, z + h, d) for h in (-.45, 0)
                            for t, d, z in ((x, 45, 8), (x + 6, 45, 8), (x + 6, 56, 3.8), (x, 56, 3.8))])
        else:
            for j in range(24):
                b("deck", x, x + 6, 3, 8 - j * .175, 45 + j * 11 / 24, 45 + (j + 1) * 11 / 24)
            for t in (x + .1, x + 3, x + 5.9):
                m.beam("metal", f.at(t, 8.93, 45), f.at(t, 4.73, 56), .09, .09, [u[0], 0, -u[1]])
                for j in range(7):
                    b("metal", t - .04, t + .04, 7.8 - j * .7, 8.93 - j * .7, 45 + j * 11 / 6, 45.08 + j * 11 / 6)
    for parts in m.tris.values():
        for part in parts:
            part[:, :, 1] -= 4
    return m


here = Path(__file__)
hall(False).save(here.with_suffix(".glb"))
hall(True).save(here.with_name(here.stem + "-far.glb"))
