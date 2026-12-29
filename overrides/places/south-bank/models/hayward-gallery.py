"""Hayward Gallery. Survey roof heights and OSM plan, estimated roof lantern
spacing and entrance setback. The high walk runs north to the concert halls."""
import numpy as np

from bank import build


def gallery(m):
    b = m.box
    m.slab("concrete", -3, 12.8, [(-17, 24), (-17, 14), (-8, 14), (-8, -23),
                                  (20, -23), (20, -12), (23, -12), (23, 14),
                                  (19, 14), (19, 22), (14, 26), (9, 21), (-4, 21), (-4, 24)])
    b("concrete", -20, -8, -3, 13.3, -23, -10)
    b("concrete", -23, -8, -3, 13.7, 1, 19)
    b("dark", -27, -23, -3, 5.5, 0, 9)
    b("concrete", -28, -7, 11, 20.8, -2, 9)
    b("concrete", -7, 20, 12.8, 20.8, -23, -3)
    b("concrete", -7, 1, 12.8, 22.9, -11, 10)
    b("edge", -7.2, 1.2, 22.9, 23.1, -11.2, 10.2)
    for x, d, nx, ny in [(-26, -.4, 5, 2), (2, -21, 5, 5)]:
        b("roof", x - .3, x + nx * 3.4, 20.8, 21, d - .3, d + ny * 3.4)
        if not m.far:
            for i in range(nx):
                for j in range(ny):
                    a, c = x + i * 3.4, d + j * 3.4
                    m.hexa("steel", [m.face.at(a + t, z, c + r) for z, l, h in [(21, 0, 3.3), (22.7, 1.55, 1.75)]
                                     for t, r in [(l, l), (h, l), (h, h), (l, h)]])
    # Public entrance below the overhang and service frontage under the deck.
    b("concrete", -34, -20, 5.42, 6, -28, 20)
    b("concrete", -20, -8, 5.42, 6, -10, 1)
    b("concrete", -34, -17, 5.42, 6, 20, 25)
    b("concrete", -34, 14, 5.42, 6, 25, 32)
    b("concrete", -34, -33.7, 6, 7, -28, 32)
    m.stairs((-32, -40), (-32, -28), 3, -.3, 6)
    for d in range(-24, 29, 8):
        b("concrete", -31, -30, -3, 5.42, d, d + 1)
    m.front((-23, 1), (-23, 18), (0, 0), 6, 11, 10)
    m.front((-20, -10), (-8, -10), (0, -20), 6, 11, 7)
    b("ochre", -22.8, -20, 0, 5.35, -19, -14)
    b("dark", -23.1, -22.8, -.3, 4.5, -18.7, -14.3)
    if not m.far:
        for z in np.arange(11.6, 20.8, .48):
            b("edge", -28.03, -28, z, z + .026, -2, 9)
            b("edge", -28, -7, z, z + .026, -2.04, -2)
        for x in range(-19, 19, 3):
            b("dark", x, x + 2.65, 7.8, 9.3, -23.1, -23)
        for d in range(-27, 30, 2):
            b("dark", -34.02, -34, 5.48, 6.95, d, d + .04)


build(__file__, gallery)
