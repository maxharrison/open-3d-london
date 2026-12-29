"""Queen Elizabeth Hall and Purcell Room. The survey separates the planted
foyer roof from the two higher halls. The skate banks and piers are estimates."""
import numpy as np

from bank import U, build


def halls(m):
    b = m.box
    # The raised foyer leaves the river side open below the slab.
    m.slab("stucco", 4.25, 5, [(-45, 9), (-29, -23), (-22, -24), (-1, -20),
                                 (-1, 27), (-7, 36), (-44, 22)])
    # Close the soffit over the skate space and carry its paving to the path.
    b("roof", -35, -4, 4.13, 4.26, -1, 23)
    b("stucco", -36, -5, -.55, .49, -1, 24)
    b("dark", -33, -7, -.6, 4.24, -1.1, -.99)
    m.slab("glass", 5, 10.6, [(-39, 11), (-25, -17), (-8, -17), (-8, 25), (-16, 28), (-39, 20)])
    m.slab("stucco:lip", 10.6, 11.2, [(-41, 11), (-26, -19), (-7, -19), (-7, 27), (-16, 30), (-41, 21)])
    m.front((-39, 20), (-16, 28), (-10, 0), 5, 10.55, 17)
    m.front((-39, 11), (-25, -17), (-10, 0), 5, 10.55, 22)
    b("dark", -7, 30, -3, 10, -19, 0)
    b("dark", 9, 29, -3, 12, -28, -19)
    b("stucco", -4, 23, -3, 11.5, 0, 14)
    # Splayed board-marked soffits under the upper auditorium.
    for x, y, p, q, z, top in [(-6, 32, -4, 24, 14, 19), (8, 29, -27, -5, 16, 21.3)]:
        m.hexa("stucco", [m.face.at(t, h, d) for h, gap in [(z - 4, 5), (z, 0)]
                            for t, d in [(x + gap, p + gap), (y - gap, p + gap), (y - gap, q - gap), (x + gap, q - gap)]])
        b("stucco", x, y, z, top, p, q)
        b("stucco:lip", x - .12, y + .12, top, top + .18, p - .12, q + .12)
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
            b("stucco", x - .52, x + .52, -3, 4.3, d - .52, d + .52)
            b("dark", x - .86, x + .86, 3.82, 4.25, d - .86, d + .86)
    b("stucco", -4, 31, 4.25, 5, 14, 27)
    b("stucco", 31, 39, 4.25, 5, -6, 15)
    b("stucco", -7, 9, 4.25, 5, 0, 14)
    # The restaurant is built from containers on the terrace, open beneath.
    quay = [(11.6, 28), (35, 22), (36.6, 28.2), (13.2, 34.2)]
    m.slab("stucco", 4.24, 5, quay)
    m.slab("glass", 5, 9.66, quay)
    m.slab("dark", 9.66, 9.91, quay)
    m.front((13.2, 34.2), (36.6, 28.2), (20, 24), 5.1, 9.62, 14)
    b("stucco", 8, 22, 4.25, 5, 25, 29)
    for x in (14, 23, 32):
        d = 32 - (x - 14) * .26
        b("stucco", x, x + .72, -3, 4.25, d - .8, d)
    if not m.far:
        for x in np.arange(14, 36, 1.55):
            d = 34 - (x - 14) * .256
            b("ochre" if x < 19 else "steel", x, x + .12, 5, 9.6, d - .1, d + .13)
        for x in np.arange(-5, 31, 2.5):
            b("steel", x, x + .05, 19, 19.64, 23.9, 23.95)
        b("steel", -6, 32, 19.6, 19.67, 23.9, 23.97)
        for x in np.arange(-1, 27, .31):
            m.beam("dark", m.face.at(x, 10, 19.02), m.face.at(x, 14, 24.02), .034, .032, [U[0], 0, -U[1]])
        for x in np.arange(-5, 1.9, 2.3):
            b("stucco:lip", x, x + 2.24, 4.73, 5.67, 27, 27.19)
    m.stairs((35, -17), (35, -6), 4, -.4, 5)
    m.stairs((5, 39), (5, 27), 4, .4, 5)
    # Low cast banks, steps and solid colour blocks below the deck.
    for x in (-31, -20, -11):
        m.hexa("stucco", [m.face.at(t, z, d) for h in (-2, 0)
                            for t, z, d in [(x, h + 1.5, 4), (x + 6, h + 1.5, 4),
                                            (x + 6, h + .1, 8), (x, h + .1, 8)]])
    for i in range(4):
        b("stucco:lip", -29, -19, -1, .38 + i * .16, 12 + i * .5, 12.5 + i * .5)
    if not m.far:
        for i, mat in enumerate(["ochre", "dark", "red", "steel", "red", "dark"]):
            b(mat, -32 + i * 4, -28 + i * 4, 0, 3.9, -1, -.8)
        for x in range(-37, -10, 3):
            b("steel", x, x + .06, -.4, 1.8, 26, 26.08)
        b("steel", -37, -12, 1.8, 1.87, 26, 26.08)


build(__file__, halls)
