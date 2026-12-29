"""National Theatre. OSM parts in a frame along the river, heights from LiDAR.
The balconies are open on the two public sides. Recesses, bays and the stairs
between the public decks are estimated from the river and balcony photographs."""
from pathlib import Path

import numpy as np

from kit import Model, Wall


def theatre(far):
    m = Model({"stucco": (0x777976, 0, .93), "stucco:lip": (0x939591, 0, .82),
               "soffit": (0x494D4E, 0, .91), "glass": (0x303A3D, .08, .25),
               "steel": (0x494947, .28, .6), "roof": (0x706E6A, 0, .85),
               "brick": (0x856F60, 0, .88), "door": (0x943D2B, 0, .76)})
    u = np.array([np.sqrt(.75), .5])
    v = np.array([-.5, np.sqrt(.75)])
    f = Wall(m, (0, 0), u, -v)
    b = f.box

    def block(mat, lo, hi, points):
        m.prism(mat, [x * u + y * v for x, y in points], lo, hi, "roof")

    # Workshops and scenery dock behind the two stages.
    block("brick", -3, 9.2, [(-55, -55), (-32, -55), (-28, -58), (2, -58),
                             (2, -72), (46, -72), (47, -26), (-51, -26), (-51, 8), (-55, 8)])
    b("stucco", -51, 55, -3, 10, -26, 10)
    b("glass", -49, 50, -3, 10, 10, 36)
    b("glass", -14, 50, -3, 15, 35, 51)
    b("glass", -10, 49, 10, 20, -22, 35)
    b("glass", -9, 48, 15, 20, 35, 50)

    # The high walk turns the corner by the bridge. Leave the space below clear.
    b("stucco", -62, -48, 5.12, 5.8, 9, 49)
    b("stucco", -77, -62, 5.12, 5.8, 15, 19)
    b("stucco", -48, -14, 5.12, 5.8, 36, 49)
    b("stucco", -27, -14, 5.12, 5.8, 49, 63)
    b("stucco", -27, -2, 5.12, 5.8, 63, 70)
    b("stucco", -14, 28, 5.12, 5.8, 51, 63)
    b("stucco", 28, 56, 5.12, 5.8, 51, 57)
    b("stucco", 50, 56, 5.12, 5.8, 10, 51)
    for x, y, d in [(-62, -27, 49), (-27, -2, 70), (-2, 28, 63), (28, 56, 57)]:
        b("stucco", x, y, 4.65, 6.25, d - .24, d + .08)
        if not far:
            b("steel", x, y, 6.77, 6.85, d - .13, d - .04)
            for t in np.arange(x, y, 2):
                b("steel", t, t + .055, 6.24, 6.8, d - .12, d - .05)
            for h in np.arange(4.8, 6.25, .23):
                b("soffit", x, y, h, h + .032, d + .08, d + .105)
    for x in (-56, -37, -21, -5, 11, 24, 47):
        d = 42 if x < -27 else 54
        b("stucco", x - .65, x + .65, -3, 5.15, d - .65, d + .65)
        m.beam("stucco", f.at(x, -.2, d), f.at(x, 5.2, d + 3.6), 1, 1.25, [u[0], 0, -u[1]])
    for a, h in [(Wall(m, -39 * u + 66 * v, -38 * u + 66 * v, -39 * u), -.1),
                 (Wall(m, -62 * u - 3 * v, -62 * u - 2 * v, -63 * u), -.4)]:
        if far:
            m.hexa("stucco", [a.at(t, z + j, r) for j in (-.5, 0)
                                for t, z, r in [(0, h, 0), (12, 5.8, 0), (12, 5.8, 4), (0, h, 4)]])
        else:
            for j in range(36):
                z = h + (5.8 - h) * (j + 1) / 36
                a.box("stucco", j / 3, (j + 1) / 3, z - .6, z, 0, 4)
            for r in (.1, 3.9):
                a.beam("steel", (0, h + 1), (12, 6.8), .08, .08, r)
                for j in range(7):
                    z = h + (5.8 - h) * j / 6
                    a.box("steel", 2 * j, 2 * j + .07, z - .12, z + 1, r - .04, r + .04)

    # Deep fascias with a black reveal under each coping. The two stacks turn
    # at right angles to one another where the smaller stage meets the foyer.
    for x, y, d, r, z in [(-57, -14, 17, 44, 10.2), (-55, -14, 18, 42, 13.9),
                           (-18, 55, -24, 56, 14.7), (-16, 54, -23, 54, 18.6),
                           (-11, 44, 0, 53, 23)]:
        b("soffit", x, y, z - .66, z, d, r)
        for a, c in [((x, r), (y, r)), ((x, d), (x, r)), ((y, r), (y, d))]:
            wall = Wall(m, a[0] * u + a[1] * v, c[0] * u + c[1] * v,
                        (x + y) / 2 * u + (r + d) / 2 * v)
            wall.box("stucco", 0, wall.length, z - .75, z + 1.05, -.25, .1)
            if not far:
                for h in np.arange(z - .65, z + 1, .24):
                    wall.box("soffit", 0, wall.length, h, h + .036, .1, .135)
                wall.box("stucco:lip", 0, wall.length, z + 1.05, z + 1.16, -.26, .13)
                wall.box("steel", 0, wall.length, z - .98, z - .76, -.25, -.1)
                for i in np.arange(2, wall.length, 3.6):
                    wall.box("soffit", i, i + .035, z - .75, z + 1.05, .1, .12)
    for x in (-47, -39, -31, -23, -15):
        b("stucco", x, x + .8, 5.8, 13.25, 37, 38)
        m.beam("stucco", f.at(x, 5.8, 38), f.at(x, 9.6, 42.5), .8, .9, [u[0], 0, -u[1]])
    for x in range(-12, 50, 8):
        b("stucco", x, x + .9, 5.8, 14.2, 51, 52)
    block("stucco", 10, 16, [(-44, 2), (-18, 2), (-18, 26), (-44, 26)])
    block("stucco", 20, 26, [(-8, 17), (-5, 14), (18, 14), (29, 28), (29, 48), (25, 52), (6, 52), (-8, 36)])
    block("stucco", 20, 39, [(11, 8), (11, 14), (15, 14), (15, 24), (18, 28),
                               (29, 28), (29, 33), (34, 33), (34, 15), (30, 9)])
    for x, y, d, r, z in [(-41, -18, -17, 7, 30), (-39, -19, -15, 5, 34),
                           (29, 34, 15, 33, 43), (11, 30, 9, 14, 43),
                           (30, 36, 0, 7, 33), (37, 44, 8, 15, 33), (35, 45, 42, 52, 24)]:
        b("stucco", x, y, 14, z, d, r)
        b("stucco:lip", x - .09, y + .09, z, z + .22, d - .09, r + .09)
        if not far:
            for j in np.arange(16, z, 1.2):
                b("soffit", x, y, j, j + .04, r, r + .02)
                b("soffit", x - .02, x, j, j + .04, d, r)
    for x, d in [(-14, 46), (-14, 51), (-8, 57), (-3, 57)]:
        block("stucco", 14, 27, [(x - 2.5, d), (x, d + 2.5), (x + 2.5, d), (x, d - 2.5)])
    if not far:
        for x in range(-49, 49, 2):
            d = 51 if x >= -13 else 36
            b("steel", x, x + .09, 0, 14 if d == 51 else 10, d, d + .14)
        for x in range(-53, 44, 4):
            d = -72 if x > 2 else -55
            b("glass", x, x + 3.35, 4.1, 8, d - .14, d)
            b("stucco", x, x + 3.8, 3.7, 4.1, d - .35, d)
        for d in range(-51, 5, 4):
            b("glass", -55.15, -55, 3.8, 7.6, d, d + 3.6)
        for x in (-44, -29, 4, 17):
            d = 51 if x > 0 else 36
            b("door", x, x + 3.6, 5.81, 8.6, d, d + .35)
    return m


here = Path(__file__)
theatre(False).save(here.with_suffix(".glb"))
theatre(True).save(here.with_name(here.stem + "-far.glb"))
