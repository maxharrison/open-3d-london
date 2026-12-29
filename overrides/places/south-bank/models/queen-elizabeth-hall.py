"""Queen Elizabeth Hall and Purcell Room. The survey separates the planted
foyer roof from the two higher halls. The skate banks and piers are estimates."""
import numpy as np

from bank import build


def halls(m):
    b = m.box
    # The raised foyer leaves the river side open below the slab.
    m.slab("concrete", 4.25, 5, [(-45, 9), (-29, -23), (-22, -24), (-1, -20),
                                 (-1, 27), (-7, 36), (-44, 22)])
    # Close the soffit over the skate space and carry its paving to the path.
    b("roof", -35, -4, 4.13, 4.26, -1, 23)
    b("concrete", -36, -5, -.55, .49, -1, 24)
    b("dark", -33, -7, -.6, 4.24, -1.1, -.99)
    m.slab("glass", 5, 10.6, [(-39, 11), (-25, -17), (-8, -17), (-8, 25), (-16, 28), (-39, 20)])
    m.slab("edge", 10.6, 11.2, [(-41, 11), (-26, -19), (-7, -19), (-7, 27), (-16, 30), (-41, 21)])
    m.front((-39, 20), (-16, 28), (-10, 0), 5, 10.55, 17)
    m.front((-39, 11), (-25, -17), (-10, 0), 5, 10.55, 22)
    b("dark", -7, 30, -3, 10, -19, 0)
    b("dark", 9, 29, -3, 12, -28, -19)
    b("concrete", -4, 23, -3, 11.5, 0, 14)
    # Splayed board-marked soffits under the upper auditorium.
    for x, y, p, q, z, top in [(-6, 32, -4, 24, 14, 19), (8, 29, -27, -5, 16, 21.3)]:
        m.hexa("concrete", [m.face.at(t, h, d) for h, gap in [(z - 4, 5), (z, 0)]
                            for t, d in [(x + gap, p + gap), (y - gap, p + gap), (y - gap, q - gap), (x + gap, q - gap)]])
        b("concrete", x, y, z, top, p, q)
        b("edge", x - .12, y + .12, top, top + .18, p - .12, q + .12)
        b("roof", x + .5, y - .5, top + .18, top + .28, p + .5, q - .5)
        if not m.far:
            for i in np.arange(x, y, .38):
                b("roof", i, i + .034, z, top, q, q + .03)
                b("roof", i, i + .034, z, top, p - .03, p)
            for d in np.arange(p, q, .46):
                b("roof", x - .03, x, z, top, d, d + .035)
    b("dark", -4, 1, 14.4, 18.8, 24, 24.35)
    for x in (-3.7, -2, -.3):
        b("glass", x, x + 1.16, 14.7, 18.5, 24.35, 24.46)
    for x in range(10, 28, 5):
        b("roof", x, x + 3.8, 21.58, 23.2, -15, -8)
    for x in (-33, -23, -13, -3):
        for d in (4, 14, 22):
            b("concrete", x - .52, x + .52, -3, 4.3, d - .52, d + .52)
            b("dark", x - .86, x + .86, 3.82, 4.25, d - .86, d + .86)
    b("concrete", -4, 31, 4.25, 5, 14, 27)
    b("concrete", 31, 39, 4.25, 5, -6, 15)
    b("concrete", -3, 32, 4.25, 5, -34, -28)
    b("concrete", -4, 8, 4.25, 5, -28, -19)
    b("concrete", -14, -3, 4.25, 5, -34, -19)
    b("concrete", -7, 9, 4.25, 5, 0, 14)
    m.stairs((-26, -31), (-14, -31), 3.6, -.4, 5)
    m.stairs((0, -30), (0, -33.8), 5, 5, 6)
    m.stairs((35, -17), (35, -6), 4, -.4, 5)
    m.stairs((5, 39), (5, 27), 4, .4, 5)
    # Low cast banks, steps and solid colour blocks below the deck.
    for x in (-31, -20, -11):
        m.hexa("concrete", [m.face.at(t, z, d) for h in (-2, 0)
                            for t, z, d in [(x, h + 1.5, 4), (x + 6, h + 1.5, 4),
                                            (x + 6, h + .1, 8), (x, h + .1, 8)]])
    for i in range(4):
        b("edge", -29, -19, -1, .38 + i * .16, 12 + i * .5, 12.5 + i * .5)
    if not m.far:
        for i, mat in enumerate(["ochre", "dark", "red", "steel", "red", "dark"]):
            b(mat, -32 + i * 4, -28 + i * 4, 0, 3.9, -1, -.8)
        for x in range(-37, -10, 3):
            b("steel", x, x + .06, -.4, 1.8, 26, 26.08)
        b("steel", -37, -12, 1.8, 1.87, 26, 26.08)


build(__file__, halls)
