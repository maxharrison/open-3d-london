"""Cinema under Waterloo Bridge. Keep the roof below the bridge girders.
The long flank follows the OSM kinks. The blank canopy replaces the display."""
from bank import U, build


def cinema(m):
    b = m.box
    m.slab("concrete", -4, 5.7, [(-12, -63), (18, -62), (18, -33), (21, -33),
                                 (21, -28), (18, -28), (17, 2), (14, 2), (14, 32),
                                 (13, 32), (13, 61), (-13, 61), (-13, 31), (-14, 31),
                                 (-14, 4), (-17, 4), (-17, -10), (-20, -10), (-20, -39),
                                 (-17, -39), (-17, -51), (-12, -55)])
    b("dark", -16, 17, -3, 3.25, 60, 68.5)
    m.front((-16, 68.5), (17, 68.5), (0, 62), -.4, 3.24, 22)
    m.front((17, 61), (17, 68.5), (0, 62), -.4, 3.24, 5)
    b("dark", -17, 18, 3.25, 3.43, 61, 71)
    b("red", -17, 18, 3.43, 5.72, 61, 71)
    b("steel", -17.1, 18.1, 5.72, 5.91, 61, 71.1)
    m.front((14, 3), (14, 32), (0, 0), 0, 5.6, 14)
    m.front((13, 32), (13, 59), (0, 0), 0, 5.6, 13)
    b("edge", 13, 14.2, 5.6, 6.3, 3, 59)
    b("dark", 13.1, 15, 2.95, 3.18, 4, 31)
    m.front((-20, -37), (-20, -11), (0, 0), -.1, 5.65, 15)
    if not m.far:
        for t in range(-168, 180, 2):
            b("roof", t / 10, t / 10 + .034, 3.44, 5.72, 71, 71.06)
        for x, d in ((14.24, 3), (13.24, 32)):
            for j in range(5):
                p, q = d + 5 * j, d + 5 * (j + 1)
                for a, c in ((0, 5.6), (5.6, 0)):
                    m.beam("steel", m.face.at(x, a, p), m.face.at(x, c, q), .12, .12, [U[0], 0, -U[1]])
        for d in range(-36, -10, 4):
            b("steel", -20.7, -20, -.3, 5.75, d, d + .16)


build(__file__, cinema)
