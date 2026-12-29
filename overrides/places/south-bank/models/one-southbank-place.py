"""Five roof steps facing York Road, from the OSM parts and LiDAR."""
from place import build


def offices(m):
    edges = [((-38.6, -30.4), (6.5, -45.5)), ((-31.7, -9.1), (17.1, -25.1)),
             ((-28.9, -.6), (21, -17.7)), ((-23.8, 14.9), (28.8, -2.7)),
             ((-20.3, 25.4), (34.1, 7.4)), ((-14.3, 43.6), (43.1, 24.7))]
    for i, (h, n) in enumerate([(27, 6), (39, 9), (42.5, 10), (51, 12), (55, 13)]):
        ring = [*edges[i], *reversed(edges[i + 1])]
        m.office(ring, h, n, [0, 1, 2, 3] if i == 4 else [0, 1, 3], "bronze")


build(__file__, offices)
